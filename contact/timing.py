"""Bracketing a common time with two uniform exposures per light."""

from slopes import rational, sequence


def estimate(first, second, target=0, curvature=1):
    """Inputs are (centre, duration, linear mean). Return estimate and error bound."""
    t, m = rational(target), rational(curvature)
    s, u, x = map(rational, sequence(first, 3))
    r, v, y = map(rational, sequence(second, 3))
    if not s < t < r or min(u, v, m) < 0:
        raise ValueError('need a strict bracket, nonnegative durations and curvature')
    a, b = t-s, r-t
    left, right = b/(a+b), a/(a+b)
    variance = (left*u*u + right*v*v)/12
    return left*x + right*y, m*(a*b + variance)/2
