"""Largest squared change inside one two-zone mask rectangle."""
from fractions import Fraction as F
from math import gcd


def extreme(span, effect, rows, integer=False):
    """span is the pair of maximal differences or suprema in loss units.

    For the integer problem pass the integer spans, not the open upper limits.
    Return a squared numerator and direction scaled to the boundary.
    """
    rows = tuple(rows)
    if any(len(x) != 2 or any(type(k) is not int or k < 0 for k in x)
           for x in (span, effect, *rows)):
        raise ValueError('expected pairs of nonnegative integers')
    active = [(x, y) for x, y in rows if x or y]
    if not active:
        delta = tuple(n if weight else 0 for n, weight in zip(span, effect))
    else:
        a, b = active[0]
        if any(a*y != b*x for x, y in active):
            return 0, (0, 0)
        d = gcd(a, b)
        primitive = (b//d, -a//d)
        limit = min(F(n, abs(p)) for p, n in zip(primitive, span) if p)
        scale = int(limit) if integer else limit
        delta = tuple(p*scale for p in primitive)
    score = sum(e*k*k for e, k in zip(effect, delta))
    assert all(x*delta[0] + y*delta[1] == 0 for x, y in active)
    return (score, delta) if score else (0, (0, 0))
