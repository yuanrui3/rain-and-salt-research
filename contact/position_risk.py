"""Sufficient minimax comparisons for coordinatewise monotone response fields."""
from fractions import Fraction as Q


def width(rows):
    if not rows:
        raise ValueError('no admissible shift')
    widths = []
    for row in rows:
        bound = Q(1)
        for _, slope, radius in row:
            if radius < 0:
                raise ValueError('invalid radius')
            if slope:
                bound = min(bound, Q(2*radius, abs(slope)))
        widths.append(bound)
    return max(widths)


def order(d1, w1, d2, w2):
    if not (0 <= w1 <= d1 <= 1 and 0 <= w2 <= d2 <= 1):
        raise ValueError('inconsistent width and diameter')
    if d1 < w2 or (d1 < d2 == 1):
        return 'smaller'
    if d2 < w1 or (d2 < d1 == 1):
        return 'larger'
    if d1 == d2 and (d1 == 1 or w1 == w2 == d1):
        return 'equal'
    return 'unresolved'
