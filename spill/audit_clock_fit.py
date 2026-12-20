"""Exact comparison with full interval enumeration and direct moisture products."""
from fractions import Fraction as F
from itertools import product

from clock_fit import solve
from test_clock_bound import fit, width


def check(r,b):
    a,best = solve(r,b)
    assert (a,best)==fit(r,b)
    scales = {a,F(0),F(1),F(1,2)}
    if sum(b):
        scales.add(F(sum(r),sum(b)))
    for scale in scales:
        high = width(r,b,scale)
        # Change log units to make all rates integer multiples of log 2.
        # This leaves the best scale unchanged and permits exact rational products.
        den = scale.denominator
        ceiling = 1-F(1,2)**int(high*den)
        worst = error = F(0)
        for start in range(len(r)):
            u = v = F(1)
            gap = F(0)
            for j in range(start,len(r)):
                u *= F(1,2)**(r[j]*den)
                v *= F(1,2)**(b[j]*scale.numerator)
                gap += r[j]-scale*b[j]
                worst = max(worst,abs(gap))
                error = max(error,abs(u-v))
        assert worst==high and error<=ceiling
        if scale==0 or not any(r):
            assert error==ceiling


def controls():
    for r,b in [([],[]),([0,0,0],[0]*3),([0,2,1],[0]*3),([2,0,0,2],[1]*4),
                ([3,1,0,2],[0,0,1,0]),([3,0,1],[1,3,2]),([1,0,0,0],[0,1,1,1])]:
        check(r,b)
    for r,b in [([-1],[1]),([1],[-1]),([1],[1,0]),([0.1],[1])]:
        try:
            solve(r,b)
        except ValueError:
            continue
        raise AssertionError('invalid input accepted')
    assert solve([F(1,3),F(2,3)],[F(1,2),1])==(F(2,3),0)
    assert solve([2,0,0,2],[1]*4)==(F(2,3),F(4,3))
    for n in (4,7,13):
        for t in range(5):
            r = tuple(F((k*k+3*t)%7,1+k%3) for k in range(n))
            b = tuple(F((k+2*t)%4,1+(k+t)%5) for k in range(n))
            a,d = solve(r,b)
            assert (a,d)==fit(r,b) and d==width(r,b,a)
    # A long straight segment and repeated prefix positions have many ties.
    rates = [n%4 for n in range(10000)]
    assert solve([v*3 for v in rates],rates)==(3,0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    controls()
    count = 0
    for n in (1,2,3):
        for r,b in product(product(range(3),repeat=n),repeat=2):
            check(r,b)
            count += 1
    print(count,'exact scale, prefix width and moisture checks plus controls passed')
