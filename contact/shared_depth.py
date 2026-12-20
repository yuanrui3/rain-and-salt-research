"""Exact row tests for fixed wet masks and piecewise uniform drying."""
from fractions import Fraction


def rank(rows, width):
    a = [[Fraction(x) for x in row] for row in rows]
    if any(len(row) != width for row in a):
        raise ValueError("inconsistent observation dimensions")
    k = 0
    for col in range(width):
        pivot = next((i for i in range(k, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[k], a[pivot] = a[pivot], a[k]
        for i in range(k+1, len(a)):
            factor = a[i][col]/a[k][col]
            a[i] = [x-factor*y for x, y in zip(a[i], a[k], strict=True)]
        k += 1
    return k


def requirements(zones):
    """Each zone gives (one wet, both wet unequal) site counts."""
    depth, rough = [], []
    for i, (single, shared) in enumerate(zones):
        if any(type(n) is not int or n < 0 for n in (single, shared)):
            raise ValueError("expected nonnegative site counts")
        row = tuple(int(i == j) for j in range(len(zones)))
        if single:
            depth.append(row)
        if single or shared:
            rough.append(row)
    return depth, rough


def identified(observations, zones):
    """Return decisions for depth, roughness, roughness given signed depth."""
    d, r = requirements(zones)
    a = list(observations)
    n = len(zones)
    start, depth, rough = (rank(a+extra, n) for extra in ([], d, r))
    assert start <= depth <= rough
    return start == depth, start == rough, depth == rough
