"""Weak majorization of equally weighted nonnegative drift magnitudes."""
from fractions import Fraction as Q
from itertools import accumulate
from typing import NamedTuple


class Witness(NamedTuple):
    count: int
    threshold: Q
    mean_excess_gap: Q


class Comparison(NamedTuple):
    gaps: tuple[Q, ...]
    high_worse: Witness | None
    low_worse: Witness | None


def excess(xs, threshold):
    return sum((x-threshold for x in xs if x > threshold), Q(0))


def compare(high, low):
    h, l = (tuple(map(Q, values)) for values in (high, low))
    if not h or len(h) != len(l) or min(h+l) < 0:
        raise ValueError("use nonempty matched vectors of nonnegative magnitudes")
    def ordered(xs):
        return sorted(xs, reverse=True)
    deltas = (x-y for x, y in zip(ordered(h), ordered(l), strict=True))
    gaps = tuple(s/k for k, s in enumerate(accumulate(deltas), 1))

    def witness(sign, smaller):
        k = max(range(len(h)), key=lambda j: sign*gaps[j])
        if sign*gaps[k] <= 0:
            return None
        t = ordered(smaller)[k]
        gap = (excess(h, t)-excess(l, t))/len(h)
        assert sign*gap*len(h) >= sign*gaps[k]*(k+1) > 0
        return Witness(k+1, t, gap)
    return Comparison(gaps, witness(1, l), witness(-1, h))
