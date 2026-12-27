"""Validate independent grouping with constructed data only."""
from itertools import product
import numpy as np
from diagonal import audit, weights
from modes import measure


def verify(a,one):
    n,values = audit(a,one)
    m,terms = measure(a,one)
    expected = [*terms,sum(terms),4*(terms[1]+terms[3]),16*terms[3]]
    assert n==m
    np.testing.assert_allclose(values,expected,atol=1e-15,rtol=0)
    return values


def run():
    for size in range(2,10):
        for one in (True,False):
            freq = np.zeros((4,size),int)
            for x,y,u in product(range(size),repeat=3):
                v = y+u-x
                if 0<=v<size and (not one or abs(u-x)==1):
                    freq[np.arange(4),[x,y,u,v]] += 1
            for row in freq:
                np.testing.assert_array_equal(row,weights(size,one))
    for one in (True,False):
        for seq in product((-.25,0,.5),repeat=4):
            z = np.array(seq)[:,None,None]
            verify(z,one)
            a = np.concatenate([z,z[::-1],z*z],axis=2)
            b = np.concatenate([a,-a],axis=1)
            v = verify(b,one)
            r = verify(-b[::-1],one)
            np.testing.assert_allclose(v,r,atol=1e-15,rtol=0)
            if not one:
                assert v[1]==v[2]
        x = np.arange(218)[:,None,None]/256
        assert verify(x,one)[-1]==0
        assert verify(x*x,one)[-1]>0
        assert sum(weights(218,one))==(94178 if one else 6906894)
        rng = np.random.default_rng(713)
        for dim in (1,3):
            field = rng.uniform(-.1,.1,(218,16,dim))
            verify(field,one)
    for bad in (np.ones((1,2,1)),np.ones((2,0,1)),np.ones((3,3)),
                np.full((3,1,1),np.nan),np.full((2,2,1),np.inf)):
        for fn in (measure,audit):
            try:
                fn(bad)
            except ValueError:
                continue
            raise AssertionError('accepted malformed array')
    print('PASS diagonal, adjacent enumeration, four endpoint frequencies and invented full-size patches')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
