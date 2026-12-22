"""No weather files. Check support bounds on invented tangent curves."""
import numpy as np
from radius import box, search, curve, response, objective

rng = np.random.default_rng(10071)
f = curve(rng.normal(size=64),rng.uniform(.39,.45,64))
g = lambda x: (np.array([x,.1*x]),np.array([1.,.1]))
for fn in (f,g):
    for p,q in (((0,0),(1,1)),((0,1),(0,1)),((.3,.8),(.8,.3))):
        _,lo,hi,_,_ = search(fn,p,q)
        assert lo==0 and hi < 1e-9
    for _ in range(80):
        p,q = rng.random((2,2))
        A,B = response(fn,p),response(fn,q)
        centre = rng.random(2)
        half = rng.random(2)*np.minimum(centre,1-centre)
        lower,trial = box(fn,A,B,centre,half)
        assert np.all(abs(trial[1]-centre) <= half+1e-14)
        for d in rng.uniform(-1,1,(10,2)):
            C = response(fn,centre+half*d)
            r = C-(A+B)/2
            v = (A-B)/2
            y = objective(A,B,C)
            assert lower <= y
            assert abs(y*y-(r@r+v@v+2*abs(v@r)))<1e-13
        if fn is g:
            assert search(fn,p,q)[2]<1e-9
for x in np.linspace(.001,.999,50):
    eps = 1e-4
    derivative = (f(x+eps)[0]-f(x-eps)[0])/(2*eps)
    assert np.linalg.norm(derivative-f(x)[1]) < 1e-8
    assert np.linalg.norm(f(x+eps)[0]+f(x-eps)[0]-2*f(x)[0]) < 1.1*eps**2
for limit in (0,8,64):
    _,lo,hi,n,_ = search(f,[.1,.9],[.7,.9],limit)
    assert 0<=lo<=hi and n<=limit
    if limit:
        assert lo>=prev[0]-1e-10 and hi<=prev[1]+1e-10
    prev = lo,hi
print('PASS affine, static, reversed, 1600 rectangle probes and derivative checks')
