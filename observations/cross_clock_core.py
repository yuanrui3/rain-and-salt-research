"""Measurement and scoring routines for a controlled time-skip comparison."""
from math import exp,expm1,fsum,log1p,sqrt
import numpy as np

TIMES = (15,85,120,155,225)
DESIGNS = ('fixed','FF','RR','FR','RF','average')
ARMS = ('main','both','scaled','coarse')
TIE = 1e-12


def close(a,b,tol=1e-10):
    assert np.isfinite(a).all() and np.isfinite(b).all()
    np.testing.assert_allclose(a,b,rtol=0,atol=tol,equal_nan=False)


def scalar(state,event,seconds):
    """Integrate a single branch including melt and new ice, in hours."""
    h,r = map(float,state)
    off,fetch,_,air,water,sun,cloud,wind,rain,rh,frost = map(float,event)
    def clip(x):
        return min(1.,max(0.,x))
    def ramp(x):
        v = clip(x)
        return v*v*(3-2*v)
    sun = max(0.,sun)
    cloud = clip(cloud)
    night = 1-ramp(sun*6)
    rain = max(0.,rain)
    liquid = rain*ramp((air+1)/2)
    wind_term = .34*max(0.,wind)*(.12+.88*(fetch+off-fetch*off))
    exchange = 11+wind_term+1.16*liquid
    mix = .57+2.15*off+wind_term+.9*liquid
    flux = 224*sun*(1-.72*cloud)-20*night*(1-.84*cloud)
    a = (exchange*air+mix*max(water,0.)+flux)/85
    b = (exchange+mix)*3.6/(4186*(.025+.255*off*off))
    goal = clip(clip(rh/100)*night*ramp(-air/3)+.4*(rain-liquid)+frost)
    rate = .23+.8*sun+.22*liquid+.12*max(air,0.)
    t = seconds/3600
    if h<0 and h+a*t<0:
        return h+a*t,goal+(r-goal)*exp(-rate*t)
    if h<0:
        t += h/a
        h = 0.
    elif a<0:
        freeze = log1p(-b*h/a)/b
        if t>=freeze:
            age = t-freeze
            return a*age,-goal*expm1(-rate*age)
    return h*exp(-b*t)-a*expm1(-b*t)/b,0.


def continue_all(q,e,advance):
    """q has two or four states per pair. e has one common weather row per pair."""
    assert q.ndim==3 and q.shape[1:] in ((4,2),(2,2)) and e.shape==(len(q),11)
    assert np.isfinite(e).all() and np.isfinite(q).all()
    n,c,_ = q.shape
    events = np.repeat(e,c,axis=0)
    flat = q.reshape(n*c,2)
    out = []
    for t in TIMES:
        w = events.copy()
        w[:,2] = t
        evolved = advance(flat.copy(),w,0)
        oracle = [scalar(x,r,t) for x,r in zip(flat,events,strict=True)]
        close(evolved,oracle)
        out.append(evolved.reshape(n,c,2))
    return np.stack(out)


def light_bank(states,gate,material,shade,precision,mode):
    assert precision in ('raw','byte') and mode in ('reference','neural')
    assert states.shape==(5,*gate.shape,2)
    width = np.clip(-states[...,0]/1.6,0.,1.)
    raw = .85*states[...,1]*(width**2*(3-2*width))
    assert np.all((raw>=0)&(raw<=1))
    f = raw if precision=='raw' else np.floor(255*raw+.5)/255.
    mat = material(f,np.broadcast_to(gate,f.shape),mode)
    assert mat.shape==(*f.shape,16,4)
    close(np.linalg.norm(mat[...,:3],axis=-1),1.)
    light = shade(mat)
    assert light.shape==mat.shape and np.isfinite(light).all()
    return light


def measure(light,copy=False):
    """Return a signed response per schedule, pair, site and lamp."""
    assert light.ndim==5 and light.shape[0]==5 and light.shape[2:]==(4,16,4)
    contrast = light[:,:,::2]-light[:,:,1::2]
    if copy:
        contrast = np.repeat(contrast[:,:,:1],2,axis=2)
    idx = np.array([0,1,3,4])
    lamp = np.arange(4)
    def select(t):
        return np.moveaxis(contrast[t,...,lamp],0,-1)
    forward,reverse = select(idx),select(idx[::-1])
    return dict(fixed=contrast[2],FF=forward,RR=reverse,
                FR=np.stack((forward[:,0],reverse[:,1]),axis=1),
                RF=np.stack((reverse[:,0],forward[:,1]),axis=1),
                average=(forward+reverse)*.5)


def primary(light,target):
    actual,repeat = measure(light),measure(light,True)
    assert target.shape==(len(actual['fixed']),16,4)
    def drift(x):
        return np.sqrt(np.mean((x[:,1]-x[:,0])**2))
    return np.array([(drift(actual[key]),np.mean(abs(actual[key]-target[:,None])),
                      drift(repeat[key])) for key in DESIGNS])


def independent(light,target):
    """Form raw lamp records first. Difference schedules before weather orders."""
    answer = []
    for design in DESIGNS:
        diffs,errors,copied = [],[],[]
        for j in range(4):
            f,r = (0,1,3,4)[j],(4,3,1,0)[j]
            def get(column,late):
                if design=='average':
                    return .5*(light[f,:,column,:,j]+light[r,:,column,:,j])
                time = 2 if design=='fixed' else (f if design[int(late)]=='F' else r)
                return light[time,:,column,:,j]
            a,b = get(0,False),get(1,False)
            c,d = get(2,True),get(3,True)
            changes = [(c-a)-(d-b),(get(0,True)-a)-(get(1,True)-b)]
            for row,store in zip(changes,(diffs,copied),strict=True):
                store.extend(np.sum(row**2,axis=1))
            for u,v in ((a,b),(c,d)):
                errors.extend(np.sum(abs(u-v-target[...,j]),axis=1))
        n = len(target)*64
        answer.append((sqrt(fsum(diffs)/n),fsum(errors)/(2*n),sqrt(fsum(copied)/n)))
    return np.array(answer)


def sign(x):
    return int(x>TIE)-int(x< -TIE)


def results(banks,target):
    assert set(banks)==set(ARMS)
    scores,checks = {},{}
    for arm in ARMS:
        s = primary(banks[arm],target)
        t = independent(banks[arm],target)
        close(s,t)
        close(s[[0,1,2,5],2],0.,TIE)
        close(t[[0,1,2,5],2],0.,TIE)
        scores[arm],checks[arm] = s,t
    comparisons = {}
    for control in ('main','scaled','coarse'):
        d = scores['both']-scores[control]
        check = checks['both']-checks[control]
        close(d,check)
        assert [sign(v) for v in d.flat]==[sign(v) for v in check.flat]
        reversal = np.array([[sign(v)*sign(x)==-1 for v,x in zip(row,d[0],strict=True)]
                             for row in d])
        comparisons[control] = d,reversal
    return scores,comparisons
