"""Enclose the angular factor and propagate printed-mean rounding."""
from fractions import Fraction as F
from functools import lru_cache
from math import factorial

EPS = F(1, 10**14)


def trig(x, start):
    # Consecutive partial sums bracket the remainder at 0 <= x <= 1.6.
    assert 0 <= x <= F(8, 5) and start in (0, 1)
    terms = [(-1)**k*x**(2*k+start)/factorial(2*k+start) for k in range(15)]
    return sum(terms[:-1]), sum(terms)


def pi_range():
    # Machin identity. The alternating arctan tails are decreasing.
    def atan(x):
        terms = [(-1)**i*x**(2*i+1)/(2*i+1) for i in range(19)]
        return sum(terms[:-1]), sum(terms)
    a, b = atan(F(1, 5))
    c, d = atan(F(1, 239))
    return 16*a-4*d, 16*b-4*c


@lru_cache(maxsize=1)
def constant():
    def sign(x):
        s, t = trig(x, 1)
        c, d = trig(x, 0)
        if 4*x*c > t:
            return 1
        if 4*x*d < s:
            return -1
        raise ArithmeticError('root outside working precision')
    a, b = F(1), F(3, 2)
    lo, hi = pi_range()
    assert b < lo/2 and sign(a) == 1 and sign(b) == -1
    for _ in range(48):
        mid = (a+b)/2
        if sign(mid) > 0:
            a = mid
        else:
            b = mid
    lower = lo*trig(a, 1)[0]**4/(2*b)
    upper = hi*trig(b, 1)[1]**4/(2*a)
    assert 1 < lower < upper < F(4, 3) and upper-lower < F(1, 10**13)
    return lower, upper


def summary(s, r, t, s2, r2):
    s, r, t, s2, r2 = map(F, (s, r, t, s2, r2))
    if r <= EPS or min(s2, r2) <= EPS or min(s, t) < 0:
        raise ValueError('nondegenerate archived inputs required')
    m = max(F(0), (s+r-t-3*EPS)/4), (s+r-t+3*EPS)/4
    f = 2*m[0]/(r+EPS), 2*m[1]/(r-EPS)
    base = m[0]**2/(min(s2, r2)+EPS)
    simple = 3*base
    angular = 4*base/constant()[1]
    if m[1] < m[0] or f[0] > 1 or not 0 <= simple <= angular <= 1:
        raise ValueError('inconsistent summaries')
    verdict = 'rises' if f[1] < F(1, 2) else 'falls' if f[0] > F(1, 2) else 'unresolved'
    return m, f, simple, angular, verdict


def percentage(bound):
    ticks = (10000*bound)//1
    return f'{ticks//100}.{ticks%100:02d}%'
