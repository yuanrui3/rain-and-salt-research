"""Exact bounds on one scalar average or a contrast under one probe reading."""
from fractions import Fraction as Q

from sampling import partition


def extreme(probe, coeff, low, high):
    free = Q(0)
    slopes = []
    for r, c in zip(probe, coeff, strict=True):
        if r:
            slopes.append((c/r, r))
        elif c > 0:
            free += c
    positive = sum((mass for slope, mass in slopes if slope > 0), Q(0))
    remaining = max(low, min(high, positive))
    value = free
    for slope, mass in sorted(slopes, reverse=True):
        take = min(mass, remaining)
        value += take*slope
        remaining -= take
    assert remaining == 0
    return value


def bounds(reference, lower, upper, first, second=None):
    """One underlying scalar field in [0,1]. Exact limits only."""
    if any(type(n) not in (int, Q) for n in (lower, upper)) or not 0 <= lower <= upper <= 1:
        raise ValueError("expected ordered rational bounds inside the unit interval")
    measures = [reference, first]
    if second is not None:
        measures.append(second)
    weights = list(partition(*measures))
    probe = [w[0] for w in weights]
    coeff = [w[1] if second is None else w[1]-w[2] for w in weights]
    return (-extreme(probe, [-x for x in coeff], Q(lower), Q(upper)),
            extreme(probe, coeff, Q(lower), Q(upper)))
