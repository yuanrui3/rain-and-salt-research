"""A faulty signed upper endpoint may survive an aggregate check."""
from math import asin, acos, tan, sin, cos, pi
import numpy as np
from geometry import distances, reduce_sites


def field(a, b, n):
    # Each row is a pair of weather histories before and after rotation.
    angles = np.empty((164, 4, 16))
    angles[:, 0] = a
    angles[:, 1] = -a
    signs = np.where(np.arange(16) < n, -1., 1.)
    angles[:, 2] = b+a*signs
    angles[:, 3] = b-a*signs
    return np.stack((np.sin(angles), np.zeros_like(angles), np.cos(angles)), axis=-1)


def limits(a, b):
    c = cos(b)
    lam = (a/tan(a))**2
    return lam, (1-c)/(1-c+lam-c) if lam > c else None


def inspect(a, b):
    assert a > 0 and b > 0 and a+b < pi/2
    c = cos(b)
    h = 2*sin(a)
    k = cos(a)**2
    s = 4*h*h
    delta = 2*h*h*(1-c)
    ordinary = np.array([delta, 0., 0., 0., 2*delta/k])
    reversed_row = np.array([s-delta, s, 16*a*a, s*c, s/k])
    lam, critical = limits(a, b)
    failures = []
    for n in range(17):
        p = n/16
        inputs = field(a, b, n)
        expected = p*reversed_row+(1-p)*ordinary
        for rotation in (False, True):
            scores = distances(inputs, rotation)
            squared = scores**2
            for omit in (False, True):
                rms = reduce_sites(scores, omit)
                np.testing.assert_allclose(rms**2, expected, rtol=0, atol=2e-12)
            e, carried, arc, low, high = np.moveaxis(squared, -1, 0)
            signed = e-carried
            bad = (e+signed)/k
            assert np.all(high+1e-12 >= arc) and np.all(low <= arc+1e-12)
            assert (bad+1e-12 < arc).sum() == 164*n*(lam > c)
            failed = bad.mean()+1e-12 < arc.mean()
            assert failed == (critical is not None and p > critical)
            if not rotation and failed:
                failures.append(n)
            if n == 8:
                assert not failed
                assert abs(bad.mean()-s/(2*k)) < 1e-12
                assert bad.mean() < high.mean()-1e-12
            if n:
                np.testing.assert_allclose(high[:, :n], s/k, rtol=0, atol=1e-12)
                np.testing.assert_allclose(bad[:, :n], s*c/k, rtol=0, atol=1e-12)
    return lam, critical, failures


if __name__ == '__main__':
    print('sine lambda threshold failing_reversed_counts')
    for x in (.5, .6):
        lam, p, failures = inspect(asin(x), acos(.8))
        print(x, f'{lam:.10f}', '-' if p is None else f'{p:.10f}', *failures)
