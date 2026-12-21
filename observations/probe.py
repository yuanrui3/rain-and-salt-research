"""Exact signed contrast ranges for the scalar travel-time example."""
from fractions import Fraction as F


def rational(value):
    if type(value) not in (int, F):
        raise ValueError('use integers or rational numbers')
    return F(value)


def interval(a, lo, hi):
    a, lo, hi = map(rational, (a, lo, hi))
    if not 0 < a < 1 or hi < lo:
        raise ValueError('invalid speed or reading interval')
    return a, lo, hi


def first(a, lo, hi):
    """Observation interval for the displacement during the first wet event."""
    a, lo, hi = interval(a, lo, hi)
    low, high = max(lo, a/4), min(hi, (2-a)/4)
    if low > high:
        return None
    return low-(2-a)/4, high-a/4


def halfway(a, lo, hi):
    """Observation interval for the time at which the wet reading reaches 1/2."""
    a, lo, hi = interval(a, lo, hi)
    earliest, limit = 1/(2*(2-a)), (1-a)/2
    low, high = max(lo, earliest), min(hi, 1-earliest)
    if low > high:
        return None
    return max(-limit, (1+a)/2-2*high), min(limit, (3-a)/2-2*low)
