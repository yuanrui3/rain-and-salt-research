"""Two axis-independent bounds on a difference of mean squared lamp responses."""
from math import fsum, isfinite, sqrt

from horizon import terms


def combine(x, y, sign):
    nx, wx = x
    ny, wy = y
    if len(nx) != len(wx) or len(ny) != len(wy):
        raise ValueError("normal and weight counts must agree")
    return tuple(nx)+tuple(ny), tuple(wx)+tuple(sign*a for a in wy)


def energies(field):
    linear, pair, _ = terms(*field, (0, 0, 1))
    # Removing the horizon term leaves L + pair. The sphere value
    # instead has half the linear part.
    return linear, fsum([linear, 4*pair])


def bounds(x, y, evaluate=energies):
    records = [evaluate(f) for f in (x, y, combine(x, y, -1), combine(x, y, 1))]
    if any(not isfinite(a) or a < 0 for row in records for a in row):
        raise ArithmeticError("unresolved energy, re-evaluate at higher precision")
    (lx, ex), (ly, ey), (lu, eu), (lv, ev) = records
    delta = fsum([lx, ex, -ly, -ey])/4
    separate = (sqrt(lx*ex)+sqrt(ly*ey))/2
    coupled = (sqrt(lu*ev)+sqrt(lv*eu))/4
    radius = min(separate, coupled)
    return delta, separate, coupled, delta-radius, delta+radius
