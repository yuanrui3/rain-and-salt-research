"""Constructed box exposures without any rendering or weather data."""
import numpy as np
from shutter import Shutter


def close(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)


def test():
    # Mean is zero through h=1, then 1-1/h.
    f = Shutter([-4,1,4],[[0],[2]])
    close(f.average(0),[0])
    close(f.average(4),[.75])
    close(f.extrema([.5]),((0,2),(.5,0)))
    close(f.extrema([1]),((.25,4),(1,0)))
    close(f.extrema([-1]),((1,0),(1.75,4)))
    flat = Shutter([-5,-1,1,5],[[-2,7],[1,4],[4,1]])
    close(flat.extrema([1,4]),((0,0),(0,0)))
    close(Shutter([-1,1],[[3]]).extrema([2]),((1,0),(1,0)))
    rng = np.random.default_rng(4214)
    cuts = np.array([-10.,-7.,-1.,2.,3.,7.,10.])
    for _ in range(40):
        rows = rng.normal(size=(6,3))
        ref = rng.normal(size=3)
        s = Shutter(cuts,rows)
        (low,l),(high,h) = s.extrema(ref)
        assert 0<=l<=10 and 0<=h<=10
        widths = np.r_[np.linspace(.1,10,100),l,h]
        left = np.maximum(cuts[:-1],-widths[:,None])
        right = np.minimum(cuts[1:],widths[:,None])
        weights = np.maximum(0,right-left)
        weights[widths==0,2] = 1
        direct = (weights@rows)/weights.sum(1)[:,None]
        close([s.average(t) for t in widths],direct)
        errors = np.sqrt(np.mean((direct-ref)**2,axis=1))
        close((errors[-2],errors[-1]),(low,high))
        assert min(errors)>=low-1e-12 and max(errors)<=high+1e-12
    for call in (lambda:Shutter([-1,0,1],[[1],[2]]),
                 lambda:Shutter([-1,2],[[1]]),lambda:Shutter([-1,1],[[np.nan]]),
                 lambda:Shutter([-1,1],[[1],[1]]),lambda:f.extrema([1,1]),
                 lambda:f.average(-1),lambda:f.average(5)):
        try:
            call()
        except ValueError:
            continue
        raise AssertionError('invalid exposure accepted')


if __name__=='__main__':
    test()
    print('PASS shutter boundaries, reciprocal extrema and 40 vector fields')
