"""Containment of sets of possible endpoint pairs. Use rational inputs."""
from fractions import Fraction as Q
from itertools import product

from position_bounds import vertices

SQUARE = ((1,0,1), (-1,0,0), (0,1,1), (0,-1,0))


def segments(functions):
    """All ordered pairs that share a noiseless scalar reading."""
    if not functions or any(m == 0 for _,m in functions):
        raise ValueError('nonempty, nonconstant models required')
    result = set()
    for (u,v),(w,z) in product(functions, repeat=2):
        constraints = SQUARE + ((1,-1,0), (v,-z,w-u), (-v,z,u-w))
        points = set(vertices(constraints))
        if points:
            result.add((min(points),max(points)))
    return sorted(result)


def projection(first, second):
    """Which points of the first segment are contained by a point of the second?"""
    (a,b),(p,q) = first
    (c,d),(x,y) = second
    rows = SQUARE + ((a-p,x-c,a-c), (q-b,d-y,d-b))
    values = [r for r,_ in vertices(rows)]
    return (min(values),max(values)) if values else None


def gap(intervals):
    """Return an interior point of an uncovered component or None."""
    right = Q(0)
    for lo, hi in sorted(intervals):
        if right < lo:
            return Q(right+lo,2)
        right = max(right,hi)
    return Q(right+1,2) if right < 1 else None


def uncovered(first, second):
    """Return a concrete first-design pair that no second-design pair contains."""
    for line in first:
        spans = [projection(line,other) for other in second]
        r = gap([span for span in spans if span is not None])
        if r is not None:
            (a,b),(p,q) = line
            return a+r*(p-a), b+r*(q-b)
    return None
