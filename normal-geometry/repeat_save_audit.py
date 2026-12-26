"""Direct vector rollouts without using the decreasing-graph solver."""
from math import exp,expm1
import numpy as np


def simulate(h,dt,levels,a,b,edges):
    def time(x):
        return np.log1p(x*b/a)*(3600/b)
    ids = np.minimum(levels-1,np.floor(h*levels).astype(int))
    live = (ids+.5)/levels
    once = time(live)
    left = np.ones(len(live),dtype=bool)
    elapsed = np.zeros_like(live)
    step = expm1(-b*dt/3600)
    expected = np.array([-1 if j is None else j for j in edges])
    for _ in range(levels+1):
        done = left & (time(live)<=dt)
        elapsed[done] += time(live[done])
        assert (expected[ids[done]]==-1).all()
        left[done] = False
        if not left.any():
            break
        v = live[left]
        raw = v+(v+a/b)*step
        assert (raw>0).all()
        new = np.floor(raw*levels).astype(int)
        np.testing.assert_array_equal(new,expected[ids[left]])
        assert (new<ids[left]).all()
        ids[left] = new
        live[left] = (new+.5)/levels
        elapsed[left] += dt
    assert not left.any()
    ticks = np.floor(time(h)*10).astype(int)
    clock = np.zeros_like(h)
    while (ticks>=dt*10).any():
        active = ticks>=dt*10
        ticks[active] -= dt*10
        clock[active] += dt
    clock += (ticks+.5)/10
    return {'Reference':time(h),'Once':once,'Repeat':elapsed,'Clock':clock}


def verify(dt,levels,heat,ref,wait,edges,paths):
    from math import ceil
    a = (20+33-.57)*3.6/306
    b = (11+.57)*3.6/(4186*.025)
    def warm(t,h):
        rate = (11*t-20+.57)*3.6/306
        return h*exp(-b)-rate*expm1(-b)/b
    h = np.r_[(np.arange(levels)+.5)/levels,0.,1.,warm(8,warm(3,0)),warm(3,warm(8,0))]
    np.testing.assert_allclose(h,np.array(heat,float),rtol=0,atol=1e-14)
    lo,hi = 0.,1.25
    for _ in range(54):
        x = (lo+hi)/2
        t = x/1.25
        if 255*(3*t*t-2*t*t*t)<.5:
            lo = x
        else:
            hi = x
    delay = 3600*hi/a
    assert abs(delay-float(wait))<1e-10
    measured = simulate(h,dt,levels,a,b,edges)
    for name,values in dict(Reference=ref,**paths).items():
        predicted = measured[name]
        np.testing.assert_allclose(predicted+delay,np.array(values,float)+float(wait),atol=1e-7,rtol=0)
        np.testing.assert_array_equal(np.ceil((predicted+delay)/10),[ceil((v+wait)/10) for v in values])
