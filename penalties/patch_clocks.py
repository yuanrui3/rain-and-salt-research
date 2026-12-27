"""Two fixed observation clocks, one common depth dictionary."""
from patch_codec import dictionary,N,np
from patch_range import fixture,load_model,rates

T = np.arange(60)


def matrices(e,step,decoded):
    t = T[:,None]+60*np.arange(184)
    if step:
        t -= t%step
    depth = (1600+np.arange(N))/1000
    errors = np.zeros((2,60,60),np.int64)
    for speed in rates(e)[0]/3600:
        cuts = np.searchsorted(depth,t*speed,side='right')
        # For each possible count of frozen samples, intersect both depth intervals.
        a = np.pad(cuts,((0,0),(1,0)))
        a = np.pad(a,((0,0),(0,1)),constant_values=N)
        for k,b in enumerate((a,np.searchsorted(decoded,a))):
            lo = np.maximum(a[:,None,:-1],b[None,:,:-1])
            hi = np.minimum(a[:,None,1:],b[None,:,1:])
            errors[k] += N-np.maximum(hi-lo,0).sum(axis=2)
    assert not errors[0,T,T].any()
    np.testing.assert_array_equal(errors[0],errors[0].T)
    return errors


def summary(errors):
    for name,ix in [('matched',T),('reflected',59-T),('half',(T+30)%60),('independent',None)]:
        sample = errors if ix is None else errors[:,T,ix]
        a,b = sample.reshape(2,-1).mean(axis=1)
        yield name,*(f'{v:.9f}' for v in (a,b,b-a))
    d = errors[1]-errors[0]
    sums = np.array([d[T,(T+k)%60].sum() for k in T])
    assert sums.sum()==d.sum()
    yield 'cyclic',sums.argmin(),f'{sums.min()/60:.9f}',sums.argmax(),f'{sums.max()/60:.9f}'


if __name__=='__main__':
    starts,reps = dictionary()
    decoded = np.repeat(reps,np.diff(starts+[N]))
    _,_,events = fixture(load_model())
    for name,e in events.items():
        for step in (0,10):
            for row in summary(matrices(e,step,decoded)):
                print(name,step,*row)
