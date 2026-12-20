"""Check all reflected partners, controls and width extrema before scoring."""
from fractions import Fraction as F
from itertools import product
from math import isclose
import numpy as np

from paired import BASE, CAPS, cone, curves, pair_extremes, partners
from test_symmetry import J
import verify as reference


def verify_pairs():
    for p in product((1,3,7,9),repeat=5):
        a,b,c,d,e = (F(1,k) for k in p)
        for reduce in (min,max):
            expected = reduce(a,(b+c)/2,(d+e)/2),reduce(a,b,c,d,e)
            assert pair_extremes(p,J,reduce is max)==expected


def permutation(g,upper):
    # The filtered square grid is in lexicographic order. Negating both
    # coordinates reverses it. On the ring the half-turn moves eight steps.
    boxes = list(cone.cells(g) if upper else cone.rays(g))
    if not g:
        expected = [0]
    elif upper:
        expected = list(reversed(range(132)))
    else:
        expected = [0]+list(range(9,17))+list(range(1,9))
    assert partners(boxes)==expected
    if not upper:
        assert boxes[0]==((0,0),(0,0),cone.ONE)
    return np.array(expected)


def check_extrema(g,upper,values):
    other = permutation(g,upper)
    # Vector geometry and double precision endpoint arithmetic from the
    # original independent check. Work with intensities, not denominators.
    free,p,q = reference.numeric(g,upper)
    assert p.shape==q.shape==(2049-int(upper),len(other))
    x,y = 1./p,1./q
    assert np.all(x>0) and np.all(y>0)
    symmetric_a = ((x+x[:,other])/2).max(axis=1)
    symmetric_b = ((y+y[:,other])/2).min(axis=1)
    free_a,free_b = x.max(axis=1),y.min(axis=1)
    previous = F(1)
    for eta in CAPS:
        exact,index = values[eta]
        assert previous<=exact
        previous = exact
        e = float(eta)
        a = symmetric_a+e*(free_a-symmetric_a)
        b = symmetric_b+e*(free_b-symmetric_b)
        ratio = a/b
        assert abs(float(exact)-max(1.,ratio.max()))<=1.e-9
        if index is None:
            assert exact==1
        else:
            assert 0<=index<len(ratio) and abs(float(exact)-ratio[index])<=1.e-9
        if not g:
            assert exact==1
    assert isclose(float(values[F(1)][0]),free,rel_tol=0,abs_tol=1.e-9)


def geometry():
    verify_pairs()
    assert cone.N==2048 and cone.A==(45,0) and cone.B==(70,60)
    assert cone.RADII==(0,F(41,40),F(41,20))
    assert CAPS==(0,F(1,10),F(1,4),F(1,2),F(3,4),1)
    # Only the three previously published detector bounds. No observations.
    with (BASE/'results.txt').open(encoding='ascii') as handle:
        next(handle)
        previous = [next(handle).split()[:3] for _ in cone.RADII]
    results = {}
    for g,row in zip(cone.RADII,previous):
        assert F(row[0])==g
        low,high = curves(g,False),curves(g,True)
        for upper,values in enumerate((low,high)):
            check_extrema(g,bool(upper),values)
            assert values[F(1)][0]==F(row[upper+1])
        for eta in CAPS:
            l,i = low[eta]
            u,j = high[eta]
            assert 1<=l<=u
            results[g,eta] = l,u,i,j
    return results


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('PASS',len(geometry()),'pairs of bounds')
