"""Directly pack each representative trajectory in bounded batches."""
import numpy as np


def packed(t):
    age = np.maximum(0.,np.arange(0,7201,10)[None,:]-t[:,None])/3600
    depth = (20+33-.57)*3.6/306*age
    def ramp(v):
        u = np.clip(v,0.,1.)
        return u*u*(3.-2.*u)
    coverage = ramp(depth/1.25)
    frost = .85*(-.8*np.expm1(-.23*age))*ramp(depth/1.6)
    raw = np.stack([coverage,frost],axis=-1)*255
    assert np.min(abs(raw-np.floor(raw)-.5))>1e-11,'Ambiguous threshold in binary64'
    return np.floor(raw+.5).astype(np.int16)


def audit(limit,groups,counts):
    a,b = (20+33-.57)*3.6/306,(11+.57)*3.6/(4186*.025)
    end = 3600*np.log1p(b/a)/b
    assert abs(float(limit[0])-end)<1e-9
    reps = np.array([float((x+y)/2) for x,y in zip(
        [0]+[g[1] for g in groups],[g[0] for g in groups]+[limit[0]],strict=True)])
    assert np.all(np.diff(reps)>0)
    endpoints = packed(np.array([0.,end]))
    prior = endpoints[0]
    summed = np.zeros_like(prior)
    seen = np.zeros(2,dtype=int)
    for i in range(0,len(groups),128):
        sample = packed(reps[i:i+129])
        np.testing.assert_array_equal(prior,sample[0])
        prior = sample[-1]
        change = sample[:-1]-sample[1:]
        expected = np.zeros_like(change)
        for ix,(_,_,events) in enumerate(groups[i:i+128]):
            for k,c,j in events:
                assert sample[ix,k,c]==j+1 and sample[ix+1,k,c]==j
                expected[ix,k,c] += 1
        np.testing.assert_array_equal(change,expected)
        summed += change.sum(axis=0)
        seen += np.any(change,axis=1).sum(axis=0)
    np.testing.assert_array_equal(prior,endpoints[1])
    np.testing.assert_array_equal(summed,endpoints[0]-endpoints[1])
    np.testing.assert_array_equal(seen,counts)
    extras = sum(len(events)-1 for _,_,events in groups)
    assert int((endpoints[0]-endpoints[1]).sum())-extras==len(groups)
