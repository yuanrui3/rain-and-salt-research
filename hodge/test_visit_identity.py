"""Schedule and branch bounds on independent constructed data only."""
from math import fsum, sqrt
import numpy as np


def norm(x):
    return sqrt(fsum(float(y)**2 for y in x.flat)/len(x))


def check(early,late,reference):
    for array in (early,late,reference):
        assert array.shape==(2,221,3)
        np.testing.assert_allclose(np.linalg.norm(array,axis=2),1,atol=1e-14,rtol=0)
    a,b,r = (p[1]-p[0] for p in (early,late,reference))
    gap = norm(a-b)
    d1,d2 = norm(a-r),norm(b-r)
    u,v = map(norm,early-late)
    center = norm((a+b)/2-r)
    assert abs((d1*d1+d2*d2)/2-center*center-gap*gap/4)<1e-14
    assert max(d1,d2)+1e-14>=gap/2
    assert abs(u-v)-1e-14<=gap<=u+v+1e-14
    return gap,d1,d2,center,u,v


def run():
    a = np.tile([.6,0.,.8],(221,1))
    b = np.tile([-.6,0.,.8],(221,1))
    c = np.tile([0.,0.,1.],(221,1))
    pair = np.stack((a,b))
    flat = np.stack((c,c))
    # Opposing changes, and the shared reference attains the lower bound.
    g,x,y,e,u,v = check(pair,pair[::-1],flat)
    assert g==u+v and e==0 and x==y==g/2>0
    # Both schedules make the same error despite different endpoint maps.
    g,x,y,e,u,v = check(np.stack((a,a)),np.stack((b,b)),pair)
    assert g==abs(u-v)==0 and e==x==y>0 and u==v>0
    # Only one branch moves.
    g,x,y,e,u,v = check(pair,np.stack((a,c)),pair)
    assert g==v>0 and u==x==0 and y==g
    rng = np.random.default_rng(51)
    for _ in range(30):
        values = rng.normal(size=(3,2,221,3))
        values[...,2] = abs(values[...,2])
        check(*(values/np.linalg.norm(values,axis=-1,keepdims=True)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS 3 exact constructions and 30 random schedule checks')
