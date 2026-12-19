"""Bounds for the ideal clamped cosine of a registered height stencil."""

from fractions import Fraction as F
from math import sqrt


def sequence(x, n):
    if not isinstance(x, (tuple, list)) or len(x) != n:
        raise ValueError('shape')
    return x


def rational(x):
    if type(x) not in (int, F):
        raise ValueError('rational input required')
    return F(x)


def interval(pair):
    lo, hi = map(rational, sequence(pair, 2))
    if lo > hi:
        raise ValueError('reversed interval')
    return lo, hi


def secants(heights, h, tilt=((0, 0), (0, 0))):
    """West, east, south, north intervals. No result for missing data."""
    h = rational(h)
    if h <= 0:
        raise ValueError('spacing')
    drifts = tuple(map(interval, sequence(tilt, 2)))
    values = [None if x is None else interval(x) for x in sequence(heights, 4)]
    if None in values:
        return None
    result = []
    for i, (a, b) in zip((0, 2), drifts):
        left, right = values[i:i+2]
        result.append(((right[0]-left[1])/(2*h)+a, (right[1]-left[0])/(2*h)+b))
    return tuple(result)


def squared(box, light):
    """Return exact squared endpoints. Take square roots only for display."""
    x, y, z = map(rational, sequence(light, 3))
    norm2 = x*x+y*y+z*z
    if not norm2:
        raise ValueError('zero light')
    if box is None:
        return None
    p, q = map(interval, sequence(box, 2))
    pts = {(a, b) for a in p for b in q}

    def add(a, b):
        if p[0] <= a <= p[1] and q[0] <= b <= q[1]:
            pts.add((a, b))

    if z:
        add(-x/z, -y/z)
    for a in p:
        if z != x*a:
            add(a, -y*(1+a*a)/(z-x*a))
    for b in q:
        if z != y*b:
            add(-x*(1+b*b)/(z-y*b), b)
    values = [max(F(0), z-x*a-y*b)**2 / (norm2*(1+a*a+b*b)) for a, b in pts]
    return min(values), max(values)


def change(before, after, light):
    """Exact bounds as pairs (a,b) meaning sqrt(a) minus sqrt(b), and sign."""
    first = squared(before, light)
    last = squared(after, light)
    if first is None or last is None:
        return None
    sign = 'increase' if last[0] > first[1] else (
        'decrease' if last[1] < first[0] else 'includes zero')
    return (last[0], first[1]), (last[1], first[0]), sign


def display(pair):
    return sqrt(pair[0])-sqrt(pair[1])
