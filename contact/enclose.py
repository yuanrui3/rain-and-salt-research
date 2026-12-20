"""Closed dyadic intervals. Only integer operations after reading exact inputs."""
from fractions import Fraction
from math import isqrt

S = 1 << 64


def ceil(n, d):
    return -((-n)//d)


class Box:
    __slots__ = ('lo', 'hi')

    def __init__(self, lo, hi):
        if type(lo) is not int or type(hi) is not int or lo > hi:
            raise ValueError('invalid scaled endpoints')
        self.lo, self.hi = lo, hi

    def __neg__(self):
        return Box(-self.hi, -self.lo)

    def __add__(self, other):
        b = box(other)
        return Box(self.lo+b.lo, self.hi+b.hi)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-box(other))

    def __rsub__(self, other):
        return box(other) + (-self)

    def __mul__(self, other):
        b = box(other)
        p = (self.lo*b.lo, self.lo*b.hi, self.hi*b.lo, self.hi*b.hi)
        return Box(min(p)//S, ceil(max(p), S))

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = box(other)
        if b.lo <= 0:
            raise ValueError('require positive divisor')
        return self * Box(S*S//b.hi, ceil(S*S, b.lo))

    def sqrt(self):
        if self.lo < 0:
            raise ValueError('negative radicand')
        return Box(isqrt(self.lo*S), isqrt(self.hi*S-1)+1 if self.hi else 0)

    def tanh(self):
        def point(x):
            # Enclose exp(2x) after dividing its argument by 256.
            if abs(x) > 8*S:
                raise ValueError('outside Taylor range')
            z = Box(x, x)/128
            term = value = box(1)
            for i in range(1, 13):
                term = term*z/i
                value = value+term
            # Remainder <= 2/(16^13 13!) < 1/S.
            value = value+Box(-1, 1)
            for _ in range(8):
                value = value*value
            return (value-1)/(value+1)
        return Box(point(self.lo).lo, point(self.hi).hi)


def box(x):
    if isinstance(x, Box):
        return x
    q = Fraction(x)*S
    return Box(q.numerator//q.denominator, ceil(q.numerator, q.denominator))


def span(x, y):
    a, b = box(x), box(y)
    return Box(min(a.lo, b.lo), max(a.hi, b.hi))


def inner(a, b):
    return sum((x*y for x, y in zip(a, b, strict=True)), box(0))
