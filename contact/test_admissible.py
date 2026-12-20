"""Invented observations and monotone curves only."""
from fractions import Fraction as Q
from math import dist, sqrt
import random

from admissible import compatible, solve
from admissible_check import partition, direct


def verify(rows, y, expected=None):
    intervals = compatible(rows,y)
    assert intervals == partition(rows,y)
    if expected is not None:
        assert intervals == expected
    return intervals


def test():
    zero, one, half = Q(0),Q(1),Q(1,2)
    verify([[(0,0,1)]],[1],((zero,one),))
    verify([[(0,0,1)]],[2],())
    verify([[(1,-2,0)]],[0],((half,half),))
    verify([[(0,1,half)],[(1,1,half)]],[1],((zero,one),))
    verify([[(0,1,half),(0,1,half)]],[0,1],((half,half),))
    two = verify([[(0,1,0)],[(1,1,0)]],[1],((zero,zero),(one,one)))
    a,b,c,_,_ = solve(two,lambda x:(float(x),))
    assert a == .5 and abs(b-.5) < 1e-12 and c == 1
    try:
        solve((), lambda x:(0.,))
    except ValueError:
        pass
    else:
        raise AssertionError('infeasible set accepted')

    rng = random.Random(701)
    for _ in range(250):
        rows = [[(Q(rng.randint(-2,2),3),Q(rng.randint(-3,3),2),Q(rng.randint(0,4),8))
                 for _ in range(2)] for _ in range(4)]
        t = Q(rng.randrange(17),16)
        y = [u+v*t+r*rng.choice([-1,0,1]) for u,v,r in rows[0]]
        intervals = verify(rows,y)
        assert any(lo <= t <= hi for lo,hi in intervals)

    # Derivative magnitudes are constant or vary by a factor at most 1.4.
    def curve(t):
        x = float(t)
        return x+x*x/5, 1-x, 7.
    for intervals in [two,((half,half),), ((zero,one),),
                      ((zero,Q(1,5)),(Q(4,5),one)), ((zero,zero),(Q(3,10),one))]:
        r,p,s,root,chosen = solve(intervals,curve)
        check = direct(intervals,curve)
        assert max(abs(u-v) for u,v in zip((r,p,s,root),check,strict=True)) < 1e-12
        assert r <= p+1e-12 and p <= 1.2*r+1e-12
        assert p <= s+1e-12 and s <= 2*r+1e-12
        assert any(lo <= chosen <= hi for lo,hi in intervals)
        for lo,hi in intervals:
            for i in range(17):
                y = curve(lo+(hi-lo)*i/16)
                assert dist(curve(chosen),y)/sqrt(3) <= s+1e-12
    print('PASS constructed histories, 250 exact sets, chord and two-neighbour optima')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
