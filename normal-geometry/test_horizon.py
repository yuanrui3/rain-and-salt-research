"""Independent spherical polygons and limiting cancellation fixtures."""
from math import fsum, sqrt, pi, isclose
from random import Random
from hemisphere import moment
from horizon import terms, unit


def score(ns, w, h):
    return fsum(terms(ns, w, h))


def polygon(ns, w, h):
    return fsum(a*b*moment(x, y, h) for x, a in zip(ns, w)
                for y, b in zip(ns, w))


def quadrature(ns, weights, h):
    """Direct solid-angle average of the shaded response, without pair products."""
    import numpy as np
    t, w = np.polynomial.legendre.leggauss(160)
    z = .5*(t+1)[:, None]
    az = 2*pi*(np.arange(1024)+.17)/1024
    east = np.cross(h, (0, 1, 0))
    east /= np.linalg.norm(east)
    north = np.cross(h, east)
    r = np.sqrt(1-z*z)
    lamps = ((r*np.cos(az))[..., None]*east +
             (r*np.sin(az))[..., None]*north + z[..., None]*h)
    residual = np.zeros(lamps.shape[:2])
    for n, a in zip(ns, weights):
        residual += a*np.maximum(np.einsum('ijk,k->ij', lamps, n), 0)
    return float(w @ (residual**2).mean(axis=1)/2)


def check():
    rng = Random(713)
    def draw():
        return unit([rng.gauss(0, 1) for _ in range(3)])

    for count in (1, 2, 4, 9, 36):
        for trial in range(12):
            ns = [draw() for _ in range(count)]
            w = [rng.uniform(-1, 1) for _ in ns]
            h = draw()
            actual = score(ns, w, h)
            expect = polygon(ns, w, h)
            assert abs(actual-expect) < 2e-13
            assert actual >= -2e-14
            linear, pairs, _ = terms(ns, w, (1, 0, 0))
            opposite = score(ns, w, [-t for t in h])
            assert abs(actual + opposite - (linear + 2*pairs)) < 3e-13
            sphere = (actual + opposite)/2
            assert (actual-opposite)**2 <= linear*(4*sphere-linear) + 2e-13
    # A nine-site filter with one shared lamp, including cross-site terms.
    ns = [draw() for _ in range(36)]
    w = [i*j*a/256 for i in (1, 14, 1) for j in (1, 14, 1) for a in (1, -1, -1, 1)]
    for h in [(0., 0., 1.), draw(), draw()]:
        assert abs(score(ns, w, h)-quadrature(ns, w, h)) < 1e-5
    z = (0., 0., 1.)
    neg = (0., 0., -1.)
    assert score([z, z], [1, -1], z) == 0
    assert abs(score([neg], [1], z)) < 1e-16
    assert abs(score([neg, z], [1, -1], z) - 1/3) < 1e-16
    assert score([z], [1], z) == 1/3
    # The antipodal exception has nonzero d and pure odd response.
    for _ in range(8):
        assert abs(score([z, neg], [1, -1], draw()) - 1/3) < 1e-15

    # Jump of the second derivative for a transverse resultant. Subtract
    # left and right one-sided second differences to cancel smooth terms.
    from math import cos, sin
    def sample(t, ns, weights):
        return score(ns, weights, (sin(t), 0., cos(t)))

    for step in (.01, .005, .0025):
        def second(t):
            def value(x):
                return sample(x, [z, (1, 0, 0)], [1, 1])
            return (value(2*t)-2*value(t)+value(0))/t**2
        # Extrapolate the first-order error in the jump.
        jump = 2*(second(step/2)-second(-step/2))-(second(step)-second(-step))
        assert abs(jump-4/(3*pi)) < step**2
        # With d parallel, the one-sided cubic coefficient survives.
        deficit = (1/3-sample(step, [z], [1]))/step**3
        assert abs(deficit - 2/(9*pi)) < step**2
    signs = (1, -1, -1, 1)
    corners = [(i*.60, j*.48, .64) for j in (1, -1) for i in (1, -1)]
    ref = polygon(corners, signs, z)
    assert round(ref, 6) == .084560
    for _ in range(10):
        h = draw()
        a, b, c = terms(corners, signs, h)
        assert a == c == 0 and abs(b-ref) < 2e-15
        assert abs(polygon(corners, signs, h)-b) < 3e-15
    limit = 32*(sqrt(2)-1)/(9*pi)
    for k in range(3, 36):
        t = 2.**(-k)
        square = [(i*t, j*t, sqrt(1-2*t*t)) for j in (1, -1) for i in (1, -1)]
        a, b, c = terms(square, signs, draw())
        assert a == c == 0 and b > 0
        assert isclose(b/t**3, limit, abs_tol=2*t*t+1e-14)
    for ns, weights in [([], []), ([z], []), ([z], [float('inf')]),
                        ([(0, 0, 0)], [1]), ([(1, 2)], [1])]:
        try:
            terms(ns, weights, z)
        except ValueError:
            continue
        raise AssertionError('invalid inputs accepted')
    print('PASS 60 signed fields, 10 rotated horizons and 33 shrinking squares')


if __name__ == '__main__':
    check()
