"""No prediction imports. Exercise every vertex, reversal and sign boundary."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product

from envelope import (TOL, average, checked, completed, contains, energy,
                      extrema, sign, subtract)


def check():
    grid = [F(i, 4) for i in range(-4, 5)]
    rows = []
    for (a, b), d in product(combinations_with_replacement(grid, 2), grid):
        bounds = extrema(a, b, d)
        # Grid contains every possible vertex, including the half-grid cases.
        samples = [energy(F(i, 8), d) for i in range(int(8*a), int(8*b)+1)]
        assert bounds == completed(a, b, d)
        assert bounds == tuple((min(v), max(v)) for v in zip(*samples))
        for sample in samples:
            contains(bounds, sample, F(0))
        rows.append(bounds)
    assert len(rows) == 405
    points = [(F(0), F(0)), (F(1), F(1)), (F(1, 2), F(1, 8)),
              (F(3, 2), F(1, 4)), (1-F(1, 2**52), F(1, 8))]
    paths = list(product(points, repeat=2))
    for i, (w, d) in enumerate(product(paths, repeat=2)):
        checked(w, d, (F(i % 3, 2), F(i % 5, 4)))
    a = average(rows, range(0, 405, 2))
    b = average(rows, range(1, 405, 2))
    assert subtract(a, b) == tuple((-y, -x) for x, y in subtract(b, a))
    assert sign((TOL, 2*TOL)) == sign((-2*TOL, -TOL)) == 'unresolved'
    assert sign((-1, 1)) == 'unresolved'
    assert sign((TOL*2, TOL*3)) == 'positive'
    assert sign((-3*TOL, -2*TOL)) == 'negative'
    print('PASS 405 exact extrema, 625 path pairs and both strict sign thresholds')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
