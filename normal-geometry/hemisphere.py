"""Average products of two clamped cosines under a uniform directional lamp."""
from itertools import combinations
from math import atan2, fsum, hypot, isfinite, pi


def unit(x):
    if len(x) != 3 or not all(map(isfinite, x)) or not 0.5 < hypot(*x) < 2:
        raise ValueError('supply a direction near unit length')
    length = hypot(*x)
    return tuple(t/length for t in x)


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def moment(u, v, horizon, *, bisectors=False):
    u, v, h = map(unit, (u, v, horizon))
    walls = tuple(dict.fromkeys((u, v, h)))
    angles = []
    terms = []
    for a, b in combinations(walls, 2):
        axis = cross(a, b)
        sine = hypot(*axis)
        cosine = dot(a, b)
        if not sine and cosine < 0:
            return 0.
        if sine < 1e-10:
            raise ValueError('nearly parallel distinct constraints')
        angles.append(atan2(sine, cosine))
        if bisectors:
            for sign in (1, -1):
                ray = tuple(x+sign*y for x, y in zip(a, b))
                length = hypot(*ray)
                e = tuple(x/length for x in ray)
                terms.append(2*sign*sine*dot(u, e)*dot(v, e))
            continue
        # The normalized projection of b onto the plane normal to a.
        for p, q in ((a, b), (b, a)):
            proj = tuple(t/sine for t in cross(cross(p, q), p))
            terms.append(dot(u, p)*dot(v, proj)+dot(v, p)*dot(u, proj))
    area = 2*pi-(2 if len(walls) == 2 else 1)*fsum(angles)
    # With only two constraints each boundary is a full semicircle.
    edge = (2 if len(walls) == 2 else 1)*fsum(terms)
    return (2*area*dot(u, v)+edge)/(12*pi)


def squared(normals, horizon):
    """Mean square of the signed four-cell interaction. Expose roundoff."""
    if len(normals) != 4:
        raise ValueError('expected four normals')
    signs = (1, -1, -1, 1)
    return fsum((1 if i == j else 2)*signs[i]*signs[j]*moment(x, y, horizon)
                for i, x in enumerate(normals) for j, y in enumerate(normals) if i <= j)
