"""Exact diameter of a hidden scalar given a union of affine reports."""
from fractions import Fraction as Q
from itertools import combinations, product


def inequalities(first, second):
    # Each plane is a*t + b*u <= c. Each report row is intercept, slope, radius.
    yield from ((1, 0, 1), (-1, 0, 0), (0, 1, 1), (0, -1, 0))
    for (a, b, r), (c, d, s) in zip(first, second, strict=True):
        if min(r, s) < 0:
            raise ValueError('negative reading radius')
        yield b, -d, c-a+r+s
        yield -b, d, a-c+r+s


def vertices(constraints):
    for (a, b, c), (d, e, f) in combinations(constraints, 2):
        det = a*e-b*d
        if not det:
            continue
        t = Q(c*e-b*f, det)
        u = Q(a*f-c*d, det)
        if all(x*t+y*u <= z for x, y, z in constraints):
            yield t, u


def joint(first, second, t, u):
    # Use the lower endpoint of each intersection.
    return tuple(max(a+b*t-r, c+d*u-s)
                 for (a, b, r), (c, d, s) in zip(first, second, strict=True))


def diameter(reports):
    if not reports:
        raise ValueError('no admissible position')
    best = None
    for i, j in product(range(len(reports)), repeat=2):
        first, second = reports[i], reports[j]
        constraints = tuple(inequalities(first, second))
        for t, u in vertices(constraints):
            size = abs(t-u)
            if best is None or size > best[0]:
                best = size, i, j, t, u, joint(first, second, t, u)
    if best is None:
        raise ValueError('no feasible report')
    return best
