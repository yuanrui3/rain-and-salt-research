"""Decimal arctangent for the upper half plane. Caller sets precision."""
from decimal import Decimal as D, getcontext
from functools import lru_cache


def small(x):
    # atan(t) = 2 atan(t/(1+sqrt(1+t*t))). Restrict the series to [0,1/16].
    factor = 1
    while x > D('0.0625'):
        x /= 1+(1+x*x).sqrt()
        factor *= 2
    total, term = x, x
    for i in range(1, getcontext().prec+3):
        term *= -x*x
        new = total+term/(2*i+1)
        if new == total:
            return factor*new
        total = new
    raise ArithmeticError('series failed to converge')


@lru_cache(None)
def circle(precision):
    if precision != getcontext().prec:
        raise ValueError('precision mismatch')
    return 16*small(D(1)/5)-4*small(D(1)/239)


def angle(y, x):
    if y < 0 or not (x or y):
        raise ValueError('expected a nonzero point in the closed upper half plane')
    pi = circle(getcontext().prec)
    if not x:
        return pi/2
    a = abs(x)
    t = small(y/a) if y <= a else pi/2-small(a/y)
    return t if x > 0 else pi-t
