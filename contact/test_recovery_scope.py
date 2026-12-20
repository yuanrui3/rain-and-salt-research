"""Exact arithmetic for a decision margin under bounded signed errors."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path


def risk(prediction):
    # The image of t -> t^2 for 0 <= t <= 1 is the entire interval [0,1].
    return max(abs(prediction),abs(prediction-1))


def scores(low,mid,high):
    return risk(Q(1,4)+mid),risk((low+Q(1)+high)/2)


def test():
    first,second = scores(Q(0),Q(0),Q(0))
    assert (first,second) == (Q(3,4),Q(1,2))
    gap = first-second
    a,b = scores(*[gap/2]*3)
    assert a == b == Q(5,8)
    a,b = scores(*[Q(3,20)]*3)
    assert b-a == Q(1,20)
    tol = Q(1,10**9)
    a,b = scores(*[(gap-tol)/2]*3)
    assert a-b == tol
    for j in range(21):
        eps = Q(j,80)
        a,b = scores(*[eps]*3)
        assert a-b == gap-2*eps
        # Distinct error choices at each saved map.
        for x,y,z in product((-eps,0,eps),repeat=3):
            a,b = scores(x,y,z)
            assert abs(a-first)<=abs(y)
            assert abs(b-second)<=abs((x+z)/2)
            assert a-b >= gap-2*eps
        # Matched positive errors on the stamped branch and negative
        # errors on the unstamped branch realize the factor four.
        a,b = scores(*[2*eps]*3)
        assert a-b >= gap-4*eps
        if eps == gap/4:
            assert a == b
    path = Path(__file__).with_name('continuation.txt')
    limits = {}
    for line in path.read_text().splitlines():
        event,noise,x,m,*z = line.split()
        if (event,noise,m) == ('Dry','1','levels'):
            assert z[0:2] == ['yes','yes'] and z[4]=='derivative'
            limits[int(x)] = (Q(int(z[8])-int(z[7]),2**64),
                              Q(int(z[9])-int(z[6]),2**64))
    assert set(limits)==set(range(-6,7))
    low,high = map(min,zip(*limits.values(),strict=True))
    assert {x for x,(l,h) in limits.items() if l<=high} == {3,4,5,6}
    assert low > tol+2*Q('6.63e-9')
    assert high < tol+2*Q('6.64e-9')
    assert {format(float(x),'.3e') for x in (low,high)}=={'1.427e-08'}
    print('PASS signed perturbations, common shift, branch subtraction and tolerance')


if __name__=='__main__':
    test()
