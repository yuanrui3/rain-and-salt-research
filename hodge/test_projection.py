"""Check one adaptive diffuse measurement on invented normals only."""
from itertools import product
from math import cos, sin, pi, tan

import numpy as np


def recover(e, m, angle, intensity):
    axial = e @ m
    length = np.linalg.norm(e - axial * m)
    h = 1 - cos(angle)
    projection = (sin(angle) - intensity) / cos(angle) - h * tan(angle)
    return 2 * (axial * h + length * projection) - e @ e


def check():
    k = np.array([0., 0., 1.])
    count = certified = 0
    signs = set()
    worst = 0.
    phases = np.arange(72)[:, None] * pi / 36
    for tilt, b, angle in product((0, .2, .9), (.02, .2, .55), (0, .01, .1, .3, 1.1)):
        m = np.array([sin(tilt), 0, cos(tilt)])
        e = np.array([0, sin(b), cos(b)]) - k
        p = e - (e @ m) * m
        t = p / np.linalg.norm(p)
        s = np.cross(m, t)
        lamp = sin(angle) * m + cos(angle) * t
        normals = cos(angle) * m + sin(angle) * (np.cos(phases) * t + np.sin(phases) * s)
        np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-14, rtol=0)
        assert abs(lamp @ lamp - 1) < 1e-14
        dots = normals @ lamp
        assert dots.min() >= -1e-14 and abs(dots[36]) < 1e-14
        if angle > 0:
            less_tilt = sin(angle / 2) * m + cos(angle / 2) * t
            assert normals[36] @ less_tilt < 0
        intensity = np.maximum(0, dots)
        f = m - normals
        actual = np.sum(f**2, axis=1) - np.sum((e - f)**2, axis=1)
        estimate = recover(e, m, angle, intensity)
        worst = max(worst, np.max(np.abs(estimate - actual)))
        signs.update(np.sign(actual))
        count += len(normals)
        epsilon = .001
        allowance = 2 * np.linalg.norm(p) * epsilon / cos(angle)
        for delta in (-epsilon, epsilon):
            noisy = recover(e, m, angle, intensity + delta)
            assert np.max(np.abs(noisy - actual)) <= allowance + 1e-13
            mask = np.abs(noisy) > allowance + 1e-13
            assert np.all(noisy[mask] * actual[mask] > 0)
            certified += int(mask.sum())
    assert count == 3240 and {-1, 1} <= signs and worst < 1e-13
    assert certified == 6408
    print('PASS', count, 'originals, both signs, max error', worst,
          'certified noisy signs', certified, 'of', 2 * count)


if __name__ == '__main__':
    check()
