"""Exact arithmetic on nonnegative, unit-range pond inputs."""
from fractions import Fraction as Q


def unit(x):
    if not isinstance(x, Q) or not 0 <= x <= 1:
        raise ValueError('expected a rational in [0,1]')
    return x


def smooth(x):
    u = max(Q(0), min(Q(1), x))
    return u*u*(3-2*u)


def rounded(x):
    return Q((255*unit(x)+Q(1,2))//1, 255)


def gate(depth):
    p = rounded(smooth(depth*Q(4,5)))
    return smooth((p-Q(1,25))/Q(9,10))


def frost(depth, rime):
    return Q(17,20)*unit(rime)*smooth(depth*Q(5,8))


def channel(early, late, coverage, byte, opened):
    g = Q(1) if opened else unit(coverage)
    encode = rounded if byte else unit
    return g*(encode(late)-encode(early))


def suppression(early, late, coverage):
    if unit(early) == unit(late):
        return 'same'
    closed = unit(coverage) == 0
    tied = rounded(early) == rounded(late)
    return ('closed' if closed else 'open', 'tied' if tied else 'different')
