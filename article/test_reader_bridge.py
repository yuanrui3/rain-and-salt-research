"""Independently check event selection, solver calls, decoding and order averages."""
from reader_bridge import (np,obs,SURFACE,ROOT,HERE,data,grid,allocate,cube,reconcile,RESOLUTIONS,main)
from reader_coarse import ice,smooth,codes,UV,redirect_stdout,StringIO
from math import fsum,dist
from itertools import product
from unittest.mock import patch
import sys
sys.path.insert(0,str(ROOT/'inheritance'))
from replay_paths import collect

def reject(fn,*args):
    try:
        fn(*args)
    except (ValueError,AssertionError):
        return
    raise AssertionError('altered input accepted')

def source(initial,events):
    states,forcing=obs.pond.generate('train')
    ids=[]
    for j in range(0,len(states),2):
        if 24<=forcing[j,3,2]/60<=56:
            ids.extend([j,j+1])
    assert len(ids)==328
    np.testing.assert_array_equal(states[ids],initial)
    np.testing.assert_array_equal(forcing[ids,:4],events)

def segment(state,e,seconds):
    # Durations below one hour use a single step, not repeated small steps.
    h,r=map(float,state)
    x,y,_,a,w,s,c,v,p,rh,f=map(float,e)
    s=max(0.,s)
    dark=1.-smooth(s*6)
    rain=max(0.,p)*smooth((a+1)/2)
    flow=max(v,0)*(.12+.88*(x+y-x*y))
    air=11+.34*flow+1.16*rain
    mix=.57+2.15*x+.34*flow+.9*rain
    cloud=min(1,max(c,0))
    rad=224*s*(1-.72*cloud)-20*dark*(1-.84*cloud)
    h+=seconds*(air*a+mix*max(w,0)+rad)/306000
    if h>=0:
        return h/(1+seconds*(air+mix)/(4186000*(.025+.255*x*x))),0.
    goal=min(1,max(0,min(1,max(0,rh/100))*dark*smooth(-a/3)+.4*(p-rain)+f))
    amount=min(1,(.23+.8*s+.22*rain+.12*max(a,0))*seconds/3600)
    return h,(1-amount)*r+amount*goal

def replay(initial,events,starts,pred,truth):
    source(initial,events)
    for dt in RESOLUTIONS:
        _,_,_,boundary,ends,_=collect(SURFACE,obs.pond.advance,initial,events,dt,3600)
        np.testing.assert_array_equal(starts[dt],boundary['F'])
        np.testing.assert_array_equal(truth[dt].reshape(-1,2),ends['FF','target'])
        for j,name in enumerate(('early','late')):
            actual=pred[dt][j].reshape(-1,2)
            np.testing.assert_array_equal(actual,ends['FC',name])
            for i,event in enumerate(events[:,3]):
                seconds=event[2]-480
                a,b=(seconds,480) if j else (480,seconds)
                z=segment(segment(starts[dt][i],event,a),event,b)
                np.testing.assert_allclose(z,actual[i],rtol=0,atol=1e-12)
                assert codes(z)==codes(actual[i])

def manual(state,mask,mode):
    code=codes(state)[1]
    g=smooth((codes(mask)[0]/255-.04)/.90)
    k=code,g,mode
    if k not in cache:
        cache[k]=ice.evaluate(UV,code/255,100,g,net,mode)
    return max(-float(state[0]),0.),cache[k]

def check(scores,pred,truth):
    assert len(scores)==36
    for (dt,prefix,cov,mode),result in scores.items():
        target=truth[dt]
        mask=truth[dt if cov=='matched' else 10]
        for j in range(2):
            ice_errors,rough,normals=[],[],[]
            for i in range(164):
                residuals=[]
                for k in range(2):
                    u,a=manual(pred[prefix][j,i,k],mask[i,k],'neural')
                    v,b=manual(target[i,k],target[i,k],mode)
                    residuals.append((u-v,a-b))
                (x,r),(y,s)=residuals
                ice_errors.append(abs(x-y))
                rough.extend(abs(r[:,3]-s[:,3]))
                normals.extend(dist(m[:3],n[:3]) for m,n in zip(r,s,strict=True))
            oracle=[fsum(v)/len(v) for v in (ice_errors,rough,normals)]
            np.testing.assert_allclose(result[j],oracle,atol=1e-13,rtol=0)

def subsets(values):
    # Each extreme subset occurs twice. Each singleton occurs once.
    for factor in range(3):
        changes=[]
        for x,y in product((0,1),repeat=2):
            low=[x,y]
            low.insert(factor,0)
            high=low.copy()
            high[factor]=1
            changes.extend([values[tuple(high)]-values[tuple(low)]]*(2 if x==y else 1))
        yield np.array([np.mean(changes,0),np.min(changes,0),np.max(changes,0)])

assert __debug__
initial,events,starts,pred,truth=data()
replay(initial,events,starts,pred,truth)
reject(source,initial,np.concatenate((events,events[:,-1:]),axis=1))
reject(source,initial,events[[2,3,0,1,*range(4,len(events))]])
scores=grid(pred,truth)
cache={}
net=ice.load_model()
check(scores,pred,truth)
for dt in (2,0):
    values=cube(scores,dt)
    expected=np.stack(list(subsets(values)),axis=1)
    np.testing.assert_allclose(allocate(values),expected,rtol=0,atol=1e-15)
bad=scores.copy()
bad[0,10,'fixed','reference']=scores[0,10,'fixed','neural']
reject(reconcile,bad)
def different_phase(uv,f,seed,gate,model,mode):
    return ice.evaluate(uv,f,seed+1,gate,model,mode)
with patch.object(SURFACE,'evaluate',different_phase):
    reject(reconcile,grid(pred,truth))
with redirect_stdout(StringIO()) as buf:
    main()
for old,new in zip((HERE/'reader-bridge.txt').read_text().splitlines(),buf.getvalue().splitlines(),strict=True):
    if 'e-' not in old and 'e+' not in old:
        assert old==new
    else:
        x,y=old.split(),new.split()
        assert x[:-3]==y[:-3]
        np.testing.assert_allclose(list(map(float,x[-3:])),list(map(float,y[-3:])),atol=1e-12,rtol=0)
