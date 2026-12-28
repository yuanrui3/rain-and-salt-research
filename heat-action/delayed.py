"""Delayed heat pulse on the published continuous cooling cell."""
from decimal import Decimal as D,localcontext
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'normal-geometry'))
from restart_score import cell,event,scalar_codes

TIMES = np.arange(1800,7201,10)


def smooth(t):
    t = min(D(1),max(D(0),t))
    return t*t*(3-2*t)


def parameters(m):
    a,b = D(1943+1100*m)/8500,D(41652)/104650
    dep,rate = D('.8')*smooth(D(m)/3),D('.23')
    return a,b,dep,rate


def threshold(m):
    a,b,dep,rate = parameters(m)
    delay = D('.5')-1/(15*a)
    assert delay>0
    return a*((b*delay).exp()-1)/b


def analytic(m,side,k,mode):
    a,b,d,rate = parameters(m)
    if k is None:
        assert mode=='pulse'
        h = D(0)
        r = d*(1-(-rate/(15*a)).exp()) if side<0 else D(0)
        liquid = D(0)
    else:
        initial = threshold(m)+D(side).scaleb(-k)
        age = D('.5')-(1+b*initial/a).ln()/b
        assert age>0
        h = -a*age
        r = d*(1-(-rate*age).exp())
        if mode!='none':
            h = min(D(1),h+D(1)/15)
            assert (h<0)==(side<0)
            if mode=='clear' or h>=0:
                r = D(0)
        liquid = (1+b*h/a).ln()/b if h>0 else D(0)
    for stamp in TIMES:
        dt = D(int(stamp)-1800)/3600
        if dt<liquid:
            heat = (h+a/b)*(-b*dt).exp()-a/b
            frost = D(0)
        else:
            heat = min(h,D(0))-a*(dt-liquid)
            frost = d-(d-r)*(-rate*(dt-liquid)).exp()
        x = max(D(0),-heat)
        u = 255*smooth(x/D('1.25'))
        v = 255*D('.85')*frost*smooth(x/D('1.6'))
        j,f = (int(y+D('.5')) for y in (u,v))
        code = (0,0) if j<=10 or f==0 else (min(j,240),f)
        margin = min(abs(y-int(y)-D('.5')) for y in (u,v))
        yield float(heat),float(frost),code,float(margin)


def simulation(m,side,k,mode):
    if k is None:
        a,b,d,rate = cell.rates(np.array([event(-m,0)]))
        age = (TIMES-1800)/3600.
        # On the cold side the rime clock includes the pre-pulse age.
        t = age+(1/15)/(-a[0]) if side<0 else age
        return np.column_stack([age*a[0],-d[0]*np.expm1(-rate[0]*t)])
    x = float(threshold(m)+D(side).scaleb(-k))
    z = cell.advance([[x,0]],np.array([event(-m,1800)]),0)
    assert z[0,0]<0
    if mode!='none':
        z[0,0] = min(1.,z[0,0]+1/15)
        assert (z[0,0]<0)==(side<0)
        if mode=='clear' or z[0,0]>=0:
            z[0,1] = 0.
    events = np.array([event(-m,t-1800) for t in TIMES])
    return cell.advance(np.repeat(z,len(TIMES),axis=0),events,0)


def path(m,side,k,mode):
    computed = simulation(m,side,k,mode)
    truth = list(analytic(m,side,k,mode))
    np.testing.assert_allclose(computed,[x[:2] for x in truth],atol=1e-11,rtol=0)
    codes = []
    for (h,r),(_,_,expected,_) in zip(computed,truth,strict=True):
        j,_,f,_ = scalar_codes(h,r)
        code = (min(j,240),f) if f and j>10 else (0,0)
        assert code==expected
        codes.append(code)
    return computed,np.array(codes),min(x[3] for x in truth)


def report():
    for m in (2,3,4):
        print('air',-m,'threshold','%.12f'%threshold(m))
        for mode in ('pulse','none','clear'):
            for k in ([None] if mode=='pulse' else [])+[3,6,9,12]:
                a,x,u = path(m,-1,k,mode)
                b,y,v = path(m,1,k,mode)
                times = TIMES[(x!=y).any(axis=1)]
                limits = [times[0],times[-1]] if len(times) else ['-','-']
                if k is None:
                    assert min(u,v)>1e-10
                    print('margin %.10e'%min(u,v))
                print(mode,k or 'limit',*('%.8e'%t for t in abs(a-b).max(axis=0)),
                      len(times),*limits,*x[-1],*y[-1])


if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec = 60
        report()
