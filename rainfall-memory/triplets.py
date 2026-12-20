"""Exact checks for five visits with unknown tray labels and repeat counts."""
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product

from bounds import fit


def cover(values):
    """Three scalar predictions, no visit or multiplicity constraints."""
    y = sorted(set(map(Fraction, values)))
    if not y:
        raise ValueError("no observations")
    width = Fraction(0)
    witness = ()
    for group in combinations(y, 4):
        spacing = min(b-a for a, b in zip(group, group[1:]))
        if spacing > width:
            width, witness = spacing, group
    starts = []
    for x in y:
        if not starts or x > starts[-1]+width:
            starts.append(x)
    if len(starts) > 3:
        raise ArithmeticError("cover failed")
    centers = tuple(x+width/2 for x in starts)
    if max(min(abs(x-c) for c in centers) for x in y) != width/2:
        raise ArithmeticError("invalid cover witness")
    # Independently retain the smallest possible maximum block diameter.
    def diameter(a, b):
        return y[b-1]-y[a] if a < b else 0
    optimum = min(max(diameter(0, a), diameter(a, b), diameter(b, len(y)))
                  for a, b in combinations_with_replacement(range(len(y)+1), 2))
    if width != optimum:
        raise ArithmeticError("partition mismatch")
    return width/2, centers, witness


def support(visit):
    pairs = set()
    for record in visit:
        h, t = record
        pairs.add((Fraction(h), Fraction(t)))
    if not 1 <= len(pairs) <= 3:
        raise ValueError("need one to three distinct pairs per visit")
    return tuple(sorted(pairs))


def assignments(visit, first=False):
    # All three constants must appear. Every recorded pair must appear.
    # Permuting constants globally never matters at the first visit.
    rows = (combinations_with_replacement(visit, 3) if first
            else product(visit, repeat=3))
    return tuple(row for row in rows if len(set(row)) == len(visit))


def interval(values):
    lo, hi = min(values), max(values)
    return (hi-lo)/2, (hi+lo)/2


def solve(rows):
    """Return both lexicographic optima with witnesses, retaining native units."""
    visits = tuple(support(row) for row in rows)
    if len(visits) != 5:
        raise ValueError("need five visits")
    weak = tuple(cover(v[k] for row in visits for v in row) for k in (0, 1))
    options = [assignments(v, i == 0) for i, v in enumerate(visits)]
    best = [None, None]
    for choice in product(*options):
        boxes = tuple(tuple(interval(vals) for vals in zip(*track))
                      for track in zip(*choice))
        radii = tuple(max(box[k][0] for box in boxes) for k in (0, 1))
        centers = tuple(tuple(mid for width, mid in box) for box in boxes)
        for k in (0, 1):
            key = (radii[k], radii[1-k])
            if best[k] is None or key < best[k][0]:
                best[k] = key, centers, choice
    # Independent scalar check. Allow every multiplicity, but use sorted
    # ranks rather than enumerating permutations of the three constants.
    for k in (0, 1):
        scalar = min(fit([[p[k] for p in triplet] for triplet in sequence])[0]
                     for sequence in product(*(assignments(v, True) for v in visits)))
        key, centers, chosen = best[k]
        if scalar != key[0] or scalar < weak[k][0]:
            raise ArithmeticError("scalar mismatch")
        if any(set(a) != set(v) for a, v in zip(chosen, visits)):
            raise ArithmeticError("lost a measurement")
        actual = tuple(max(abs(p[j]-c[j]) for row in chosen
                           for p, c in zip(row, centers)) for j in (k, 1-k))
        if key != actual:
            raise ArithmeticError("bad joint witness")
    return weak, tuple(best)
