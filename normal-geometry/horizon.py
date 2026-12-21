"""Evaluate a shared clamped-cosine lamp on signed sums of unit normals."""
from math import asin, cos, fsum, hypot, isfinite, pi, sin


def unit(x):
    a = tuple(float(t) for t in x)
    r = hypot(*a)
    if len(a) != 3 or not isfinite(r) or r == 0:
        raise ValueError('expected a nonzero finite 3-vector')
    return tuple(t / r for t in a)


def angle(u, v):
    # Half-chord near 0, complementary half-chord near pi.
    chord = hypot(*(x-y for x, y in zip(u, v)))
    opposite = hypot(*(x+y for x, y in zip(u, v)))
    if chord <= opposite:
        return 2 * asin(.5 * chord)
    return pi - 2 * asin(.5 * opposite)


def bend(t):
    """sin t - t cos t, with the linear cancellation removed near zero."""
    if abs(t) >= .125:
        return sin(t) - t*cos(t)
    z = t*t
    return t*z*(1/3 + z*(-1/30 + z*(1/840 + z*(-1/45360 +
                z*(1/3991680 - z/518918400)))))


def terms(normals, weights, horizon):
    """Return linear, pair and horizon terms. Equal normals share a coefficient."""
    n = tuple(map(unit, normals))
    w = tuple(map(float, weights))
    h = unit(horizon)
    if not n or len(n) != len(w) or not all(map(isfinite, w)):
        raise ValueError('supply one finite weight per normal')
    grouped = {}
    for x, a in zip(n, w):
        grouped.setdefault(x, []).append(a)
    atoms = [(x, fsum(values)) for x, values in grouped.items() if fsum(values)]
    d = [fsum(a*x[k] for x, a in atoms) for k in range(3)]
    linear = fsum(t*t for t in d) / 3
    pairs = fsum(a*b*bend(angle(x, y)) for j, (x, a) in enumerate(atoms)
                 for y, b in atoms[:j]) / (3*pi)
    angles = [(x, a, angle(x, h)) for x, a in atoms]
    # sin(beta)*h - beta*x = bend(beta)*h + beta*(cos(beta)*h-x).
    q = [fsum(a*(bend(t)*h[k] + t*(cos(t)*h[k]-x[k]))
              for x, a, t in angles) for k in range(3)]
    horizon_term = fsum(s*t for s, t in zip(d, q)) / (3*pi)
    return linear, pairs, horizon_term
