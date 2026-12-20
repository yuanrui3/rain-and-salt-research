"""Only hand-constructed paths. No reports or learned model inputs."""
from fractions import Fraction as Q

from enclose import S,box,span
from transfer_bound import decide,interval,margins


def test():
    a,b = (box(0),box(0)),(box(2),box(0))
    # F(t) = (2t, 0), P = (3, 4). The maximum is 5.
    z = margins(1,4*S*S,4*S*S,4*S*S)
    assert z == 0
    r = interval(a,b,(box(3),box(4)),1,z)
    assert r.lo == r.hi == 5*S
    # F(t) = (2t, 2t(1-t)), P = (1,-1). Tangent dots are
    # nonnegative, but the middle is farther from P than either end.
    p = box(1),box(-1)
    extra = margins(1,0,-2*S*S,2*S*S)
    assert extra == 2*S*S
    hull = interval(a,b,p,1,extra)
    pair = interval(a,b,p,1,margins(1,0,-2*S*S,2*S*S,True))
    assert pair.hi**2 >= 2*S*S and pair.hi < 3*S//2 <= hull.hi
    for j in range(65):
        t = Q(j,64)
        d = (2*t-1)**2+(2*t*(1-t)+1)**2
        assert d*S*S <= hull.hi**2
    # A nonzero derivative floor can remove the excess term.
    assert margins(Q(1,2),8,-1,1) == 0
    assert margins(Q(1,2),7,-1,1) == Q(1,16)
    assert decide(pair,r) == 'win' and decide(r,pair) == 'loss'
    assert decide(r,r) == 'tie' and decide(hull,pair) == 'unresolved'
    assert decide(span(1,3),box(2)) == 'unresolved'
    for args in ((1,-1,0,1),(1,1,1,0),(-1,1,0,1)):
        try:
            margins(*args)
        except ValueError:
            continue
        raise AssertionError('accepted invalid bound')
    print('PASS displaced centre, interior maximum, two-point set and decisions')


if __name__ == '__main__':
    test()
