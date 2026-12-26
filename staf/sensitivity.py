"""Synthetic Lambertian folds. Known gains, independent centered errors."""
from fractions import Fraction
from itertools import combinations
from math import sqrt
import numpy as np


def volume(a, b, c):
    x, y, z = a
    u, v, w = b
    i, j, k = c
    return x*(v*k-w*j) + y*(w*i-u*k) + z*(u*j-v*i)


def exact_variance(rows, scales, query):
    # Cauchy-Binet expansion before and after adding the query row.
    weighted = [tuple(Fraction(x, s) for x in row)
                for row, s in zip(rows, scales)]
    denominator = sum(volume(*t)**2 for t in combinations(weighted, 3))
    numerator = sum(volume(a, b, query)**2 for a, b in combinations(weighted, 2))
    return numerator / denominator


def report():
    rays = [(15,0,20),(20,0,15),(25,0,0),(20,15,0),(20,-15,0),(15,12,16)]
    assert all(x*x+y*y+z*z == 625 and x+z > 0 for x,y,z in rays)
    for i, query in enumerate(rays):
        rows = rays[:i] + rays[i+1:]
        for factor in (1, 10):
            scales = [factor if r[1] else 1 for r in rows]
            matrix = (np.array(rows)/25) / np.array(scales)[:, None]
            u, s, vh = np.linalg.svd(matrix, full_matrices=False)
            assert s[-1] > 0
            inverse = (vh.T / s) @ u.T
            gains = []
            for target in ((0,25,0), query):
                weights = (np.array(target)/25) @ inverse
                np.testing.assert_allclose(weights @ matrix, np.array(target)/25,
                                           atol=1e-12, rtol=0)
                var = exact_variance(rows, scales, target)
                assert abs(weights @ weights - float(var)) < 1e-11
                gains.append(sqrt(var))
            yield i+1, factor, s[-1], *gains


def table():
    data = iter(report())
    for i in range(1, 7):
        equal, uneven = next(data), next(data)
        assert equal[:2] == (i, 1) and uneven[:2] == (i, 10)
        line = '| %d | ' % i + ' | '.join('%.5f' % v for v in
                                            equal[2:] + uneven[2:]) + ' |'
        yield line


if __name__ == '__main__':
    from pathlib import Path
    if not __debug__:
        raise SystemExit('Enable assertions')
    lines = Path(__file__).with_name('Sensitivity.md').read_text().splitlines()
    assert [line for line in lines if line.startswith('| ')] == [
        next(line for line in lines if line.startswith('| Omitted')), *table()]
    print('PASS six synthetic folds under both noise models')
