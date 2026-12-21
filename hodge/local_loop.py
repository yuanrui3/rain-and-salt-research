"""Local squared normal error bounds for a rectangular grid of slope changes."""
from fractions import Fraction as F


def square(changes, vertical, x, y, incoming=False):
    """Return contributing sites and a lower bound on their total squared error.

    Inputs are exact rational slope changes and conservative vertical bounds
    for the corresponding unit target normals. The caller supplies both.
    """
    i = int(incoming)
    edges = ((x+i, y), (x+1, y+i), (x+i, y+1), (x, y+i))
    sites = frozenset(edges)
    levels = [vertical[p] for p in sites]
    components = [changes[p][j % 2] for j, p in enumerate(edges)]
    if any(type(v) not in (int, F) for v in levels+components):
        raise ValueError('expected rational inputs')
    if not all(0 < v <= 1 for v in levels):
        raise ValueError('invalid vertical bound')
    z = min(levels)
    a, b, c, d = components
    loop = abs(a+b-c-d)
    return sites, (F(z*z*loop)/(2+z*loop))**2


def aggregate(weighted):
    loads = {}
    total = F(0)
    for weight, (sites, bound) in weighted:
        if type(weight) not in (int, F) or weight < 0:
            raise ValueError('invalid weight')
        for p in sites:
            loads[p] = loads.get(p, 0)+weight
            if loads[p] > 1:
                raise ValueError('overlapping weights exceed one')
        total += weight*bound
    return total
