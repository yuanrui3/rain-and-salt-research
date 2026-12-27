"""Finite grid decomposition. Rows index feature draws and columns partitions."""
import math
import numpy as np


def shares(x):
    if x.ndim!=2 or min(x.shape)<2 or not np.isfinite(x).all():
        raise ValueError('incomplete grid')
    if np.all(x==x.flat[0]):
        return None
    z=x-x.mean()
    a=z.mean(1,keepdims=True)
    b=z.mean(0,keepdims=True)
    parts=np.array([np.mean(y*y) for y in (a,b,z-a-b)])
    total=np.mean(z*z)
    def pair(values):
        v=list(values)
        return math.fsum((s-t)**2 for s in v for t in v)/(2*len(v)**2)
    ra=pair(x.mean(1))
    cb=pair(x.mean(0))
    all_pairs=pair(x.flat)
    if total<=0:
        raise ValueError('underflow')
    np.testing.assert_allclose(parts/total,[ra/all_pairs,cb/all_pairs,1-(ra+cb)/all_pairs],
                               rtol=0,atol=1e-10)
    assert abs(parts.sum()/total-1)<1e-10
    return parts/total


def check():
    np.testing.assert_allclose(shares(np.array([[0.,1.],[2.,3.]])),[.8,.2,0.])
    np.testing.assert_allclose(shares(np.array([[2.,-2.],[-2.,2.]])),[0.,0.,1.])
    assert shares(np.ones((16,4))) is None
    for x in (np.ones((4,1)),np.full((3,2),np.nan)):
        try:
            shares(x)
        except ValueError:
            continue
        raise AssertionError('accepted invalid grid')


if __name__=='__main__':
    check()
    print('PASS additive, interaction, constant and incomplete grids')
