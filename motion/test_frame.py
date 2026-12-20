"""Constructed checks for the shared tangent-frame bound in Frame.md."""
from fractions import Fraction as F
from itertools import product
from math import atan2, cos, isfinite, pi, sin
from pathlib import Path

import numpy as np


def coefficients(first, second, weights, sign):
    """Return C, A, B for one method in one patch, using numeric scalars."""
    if sign not in (-1, 1) or not len(first) == len(second) == len(weights):
        raise ValueError('frame or pairing')
    if any(not isfinite(w) or w < 0 for w in weights) or abs(sum(weights)-1) > 1e-12:
        raise ValueError('weights')
    c = a = b = 0
    for (x, y, z), (u, v, w), p in zip(first, second, weights, strict=True):
        c += p*(x*x+y*y+u*u+v*v+(z-w)**2)
        a += p*(x*u + sign*y*v)
        b += p*(y*u - sign*x*v)
    return c, a, b


def difference(pair, weights, sign):
    left, right = [coefficients(*method, weights, sign) for method in pair]
    return tuple(x-y for x, y in zip(left, right, strict=True))


def arc(parameters, lower, upper):
    """Closed unwrapped angle interval in radians. Handedness is fixed."""
    c, a, b = parameters
    if not -pi <= lower <= upper <= pi:
        raise ValueError('angle interval')
    phi = atan2(b, a)
    angles = [lower, upper]
    for k in range(-2, 3):
        t = phi + k*pi
        if lower <= t <= upper:
            angles.append(t)
    scores = [c-2*(a*cos(t) + b*sin(t)) for t in angles]
    return min(scores), max(scores)


def controls():
    # One unit is a tenth. Work with exact rational coordinates.
    def example(x, y):
        return [[F(x, 10), F(y, 10), F(0)]]

    one = (example(2, 0), example(2, 0))
    two = (example(4, 0), example(1, 0))
    up, down = example(0, 1), example(0, -1)
    for sign in (-1, 1):
        for method, lo, hi in ((one, 0, 16), (two, 9, 25)):
            c, a, b = coefficients(*method, [1], sign)
            assert b == 0 and (100*(c-2*a), 100*(c+2*a)) == (lo, hi)
        assert difference((one, two), [1], sign) == (F(-9, 100), 0, 0)
        c, a, b = difference(((up, up), (up, down)), [1], sign)
        assert b == 0 and c-2*a == -sign*F(4, 100)
        interval = arc((c, a, b), -pi/3, pi/3)
        np.testing.assert_allclose(interval, sorted([-sign*.04, -sign*.02]), atol=1e-14, rtol=0)
    # A sine term with both extrema strictly inside the allowed arc.
    assert arc((1, 0, 2), -0.9*pi, 0.9*pi) == (-3, 5)
    assert arc((1, 1, 0), 0, 0) == (-1, -1)
    for method in (one, two, (up, down)):
        for branch in method:
            contrast = np.asarray(branch[0], dtype=float)
            base = np.array([0., 0., np.sqrt(1-contrast@contrast/4)])
            a, b = base+contrast/2, base-contrast/2
            assert a[2] > 0 and b[2] > 0
            assert max(abs(a@a-1), abs(b@b-1)) < 1e-14
            np.testing.assert_array_equal(a-b, contrast)
    text = Path(__file__).with_name('Frame.md').read_text()
    for phrase in ('[0, 0.16] and [0.09, 0.25]', 'exactly −0.09',
                   '−0.04 with the original bitangent and +0.04'):
        assert text.count(phrase) == 1


def direct(pair, weights, matrix):
    # Apply a full 3D transform before subtraction. Keep normal components.
    q = np.eye(3)
    q[:2, :2] = matrix
    def loss(first, second):
        residual = first - second @ q.T
        return weights @ (residual**2).sum(axis=1)
    return loss(*pair[0]) - loss(*pair[1])


def independent():
    rng = np.random.default_rng(657)
    for size, rank in product((1, 3, 17), (0, 1, 2)):
        weights = np.arange(1., size+1)
        weights /= weights.sum()
        pair = rng.normal(size=(2, 2, size, 3))
        pair[..., rank:2] = 0
        # Optimize tr(Q^T M) from the two outer-product sums by SVD.
        cross = [u[:, :2].T @ (weights[:, None]*v[:, :2]) for u, v in pair]
        left, singular, right = np.linalg.svd(cross[0] - cross[1])
        orientation = np.linalg.det(left @ right)
        radii = []
        for sign in (-1, 1):
            c, a, b = difference(pair, weights, sign)
            radius = 2*np.hypot(a, b)
            radii.append(radius)
            np.testing.assert_allclose(arc((c, a, b), -pi, pi),
                                       (c-radius, c+radius), atol=1e-12, rtol=0)
            opt = left @ np.diag([1., sign*np.sign(orientation)]) @ right
            assert abs(np.linalg.det(opt)-sign) < 1e-12
            for scale in (-1, 1):
                observed = direct(pair, weights, scale*opt)
                assert abs(observed-(c-scale*radius)) < 1e-12
            for angle in (0., 0.4, -2.7):
                x, y = np.cos(angle), np.sin(angle)
                matrix = np.array([[x, -sign*y], [y, sign*x]])
                observed = direct(pair, weights, matrix)
                assert abs(observed-(c-2*(a*x+b*y))) < 1e-12
        assert abs(max(radii)-2*singular.sum()) < 1e-12


def patch_control():
    # Opposite correlations cancel for one global rotation. Separate
    # rotations allow both patches to reach their maxima simultaneously.
    x = np.array([[1., 0., 0.], [1., 0., 0.]])
    y = x.copy()
    y[1] *= -1
    pair = np.array([[x, y], [0*x, 0*y]])
    assert difference(pair, [0.5, 0.5], 1) == (2, 0, 0)
    assert difference(pair, [1, 0], 1) == (2, 1, 0)
    assert difference(pair, [0, 1], 1) == (2, -1, 0)
    for weights, sign in (([1], 1), ([-1, 2], 1), ([1, 1], 1), ([0, 1], 0),
                          ([1, float('nan')], 1)):
        try:
            difference(pair, weights, sign)
        except ValueError:
            continue
        raise AssertionError('accepted invalid pairing, weights or sign')


if __name__ == '__main__':
    controls()
    independent()
    patch_control()
    print('PASS shared tangent frames, exact examples, SVD extrema and independent patches')
