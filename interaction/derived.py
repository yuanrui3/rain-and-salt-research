"""Exact comparison and physical-value checks for Derived.md."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

import numpy as np


LABELS = ('reversal', 'primitive_only_tie', 'triple_only_tie', 'both_tied', 'agree')
BASE = np.array([[2., 1., 3., 1.], [1., 0., 1., 1.]])
SCALE = 16
TOL = 1e-10


def check(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=TOL, equal_nan=False)


def observe(shift):
    mh = BASE.copy()
    mh[:, 0] += np.asarray(shift)/SCALE
    mass, height = np.exp2(mh)
    readings = np.stack([mass, height, mass/height])
    a, b, c, d = readings.T
    value = np.log2(readings) @ np.array([1., -1., -1., 1.])
    check(value, np.log2((a*d)/(b*c)))
    return value


def supported_loss(vector, inverse):
    m, h, d = vector
    if not np.isfinite(vector).all() or abs(m-h-d) > TOL:
        raise ValueError('incompatible density contrast')
    return vector @ inverse @ vector


def losses(point):
    m, h = point
    primitive = m*m + h*h
    return primitive, primitive + (m-h)**2


def verify(points):
    jac = np.array([[1., 0.], [0., 1.], [1., -1.]])
    cov = jac @ jac.T
    u, s, vt = np.linalg.svd(cov)
    check(s, [3., 1., 0.])
    inverse = (vt[:2].T/s[:2]) @ u[:, :2].T
    check(jac.T @ inverse @ jac, np.eye(2))
    base = observe((0, 0))
    rejected = 0
    for p in points:
        v = observe(p) - base
        check(v, jac @ p / SCALE)
        check([v[:2] @ v[:2], v @ v], np.asarray(losses(p))/SCALE**2)
        check(supported_loss(v, inverse), losses(p)[0]/SCALE**2)
        try:
            supported_loss(v+[0., 0., 1/SCALE], inverse)
        except ValueError:
            rejected += 1
    check(rejected, len(points))
    print('compatible', len(points), 'inconsistent_rejected', rejected)


def grouped(points):
    # Independent expansion and ordered score bins. Compare with all
    # partner bins, remove self pairs, then divide each tally by two.
    bins = Counter((m*m+h*h, 2*(m*m+h*h-m*h)) for m, h in points)
    result = Counter()
    for (a, b), left in bins.items():
        for (x, y), right in bins.items():
            n = left*(right-int((a, b) == (x, y)))
            if a == x:
                key = 'both_tied' if b == y else 'primitive_only_tie'
            elif b == y:
                key = 'triple_only_tie'
            else:
                key = 'agree' if (a < x) == (b < y) else 'reversal'
            result[key] += n
    return result


def compare(points):
    counts = Counter()
    best = Fraction(0)
    example = None
    for p, q in combinations(points, 2):
        a, b = losses(p)
        x, y = losses(q)
        direction = (a-x)*(b-y)
        if direction < 0:
            key = 'reversal'
            ratio = Fraction(max(a, x), min(a, x))
            if ratio > best:
                best = ratio
                example = p, q
        elif direction > 0:
            key = 'agree'
        elif (a, b) == (x, y):
            key = 'both_tied'
        else:
            key = 'primitive_only_tie' if a == x else 'triple_only_tie'
        counts[key] += 1
    check(sum(counts.values()), len(points)*(len(points)-1)//2)
    ordered = grouped(points)
    for key in LABELS:
        check(2*counts[key], ordered[key])
        print(key, counts[key])
    if example is not None:
        print('max_ratio', best)
        for p in example:
            print('error_then_losses', *p, *losses(p))


if __name__ == '__main__':
    points = list(product(range(-4, 5), repeat=2))
    verify(points)
    compare(points)
