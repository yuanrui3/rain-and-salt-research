"""Exact contrast distribution for a shared quantizer offset (Offset.md)."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations

WEIGHTS = (1, -1, -1, 1)


def record(values):
    if (not isinstance(values, (tuple, list)) or len(values) != 4 or
            not all(type(x) in (int, F) and 0 <= x <= 255 for x in values)):
        raise ValueError('four rational codes in [0,255] required')
    return tuple(map(F, values))


def segments(*records):
    """Yield [start,end) and a tuple of simultaneous signed contrasts."""
    if not records:
        raise ValueError('empty comparison')
    jumps = defaultdict(lambda: [0]*len(records))
    current = [0]*len(records)
    for k, values in enumerate(records):
        for w, x in zip(WEIGHTS, record(values)):
            whole = int(x)
            current[k] += w*whole
            if x != whole:
                jumps[1-(x-whole)][k] += w
    start = F(0)
    for cut, steps in sorted(jumps.items()):
        yield start, cut, tuple(current)
        current = [v+w for v, w in zip(current, steps)]
        start = cut
    yield start, F(1), tuple(current)


def distribution(values):
    masses = defaultdict(F)
    for start, end, (value,) in segments(values):
        masses[value] += end-start
    return dict(masses)


def variance(values):
    """Second central moment via pairwise differences of rounding errors."""
    x = record(values)
    return -sum(WEIGHTS[i]*WEIGHTS[j]*v(x[i]-x[j])
                for i, j in combinations(range(4), 2))


def v(x):
    fraction = x % 1
    return fraction*(1-fraction)


def comparison(a, b):
    """Widths in offset space where b squared is lower, equal and higher."""
    result = [F(0)]*3
    for start, end, (x, y) in segments(a, b):
        result[1+(y*y > x*x)-(y*y < x*x)] += end-start
    return tuple(result)
