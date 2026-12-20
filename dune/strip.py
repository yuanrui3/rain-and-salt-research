"""Exact endpoint adjustment on three paired cross-shore lines."""
from fractions import Fraction as F
from itertools import chain


def intervals(spans):
    if len(spans) != 6 or any(lo > hi for lo, hi in spans):
        raise ValueError("expected six ordered spans")
    return [(F(f0)-i1, F(f1)-i0)
            for (i0, i1), (f0, f1) in zip(spans[:3], spans[3:], strict=True)]


def adjustment(spans):
    """Return per-reading tolerance and one-based line IDs for the limiting gap."""
    changes = intervals(spans)
    left = max(pair[0] for pair in changes)
    right = min(pair[1] for pair in changes)
    if left <= right:
        return F(0), None
    return (left-right)/4, (next(i+1 for i,x in enumerate(changes) if x[0] == left),
                            next(j+1 for j,x in enumerate(changes) if x[1] == right))


def cells(lines, n):
    """Return intersection, initial relief, retained counts and optional bin results."""
    if type(n) is not int or n <= 0 or len(lines) != 6 or not all(lines):
        raise ValueError("expected positive bin count and six nonempty lines")
    a = max(min(x for x, _ in row) for row in lines)
    b = min(max(x for x, _ in row) for row in lines)
    if b <= a:
        return (a, b), None, None, None
    groups = [[[] for _ in range(n)] for _ in lines]
    for row, bins in zip(lines, groups, strict=True):
        for x, y in row:
            if a <= x <= b:
                j = min(n-1, n*(x-a)//(b-a))
                bins[j].append(y)
    retained = tuple(sum(map(len, row)) for row in groups)
    initial = list(chain.from_iterable(chain.from_iterable(groups[:3])))
    relief = max(initial)-min(initial) if initial else None
    if not relief:
        return (a,b), relief, retained, None
    result = []
    for columns in zip(*groups, strict=True):
        if not all(columns):
            result.append(None)
        else:
            tolerance, witness = adjustment([(min(y), max(y)) for y in columns])
            result.append((tolerance/relief, witness))
    return (a,b), relief, retained, result
