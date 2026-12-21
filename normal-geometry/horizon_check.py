"""Independent polygon products and decimal fallbacks on signed lists."""
from collections import defaultdict
from decimal import Decimal as D, localcontext
from functools import lru_cache
from math import fsum, isfinite
from hemisphere import moment
from lamp_decimal import (direction, kernel, projection, dot, length, cross,
                          angle, circle)
from horizon_gap import energies


AXES = tuple(tuple(sign if j == k else 0 for j in range(3))
             for k in range(3) for sign in (1, -1))
PREC = 48


def collect(field):
    normals, weights = field
    grouped = defaultdict(list)
    for n, w in zip(normals, weights, strict=True):
        grouped[tuple(n)].append(w)
    return tuple(sorted((n, fsum(ws)) for n, ws in grouped.items() if fsum(ws)))


@lru_cache(maxsize=65536)
def products(a, b):
    try:
        return tuple(moment(a, b, h) for h in AXES)
    except ValueError:
        # Preserve distinct directions near parallelism.
        with localcontext() as ctx:
            ctx.prec = PREC
            x, y = direction(PREC, a), direction(PREC, b)
            return tuple(float(kernel(x, y, direction(PREC, h), projection)) for h in AXES)


def polygon_scores(field):
    atoms = collect(field)
    columns = [[] for _ in AXES]
    for i, (a, u) in enumerate(atoms):
        for b, v in atoms[i:]:
            weight = u*v*(1 if a == b else 2)
            for col, value in zip(columns, products(a, b), strict=True):
                col.append(weight*value)
    return tuple(map(fsum, columns))


@lru_cache(maxsize=65536)
def even_product(a, b, polygon):
    x, y = direction(PREC, a), direction(PREC, b)
    cosine = dot(x, y)
    if polygon:
        # 4 times full sphere product minus the linear contribution.
        opposite = sum(kernel(x, y, direction(PREC, h), projection) for h in AXES[4:])
        return 2*opposite - cosine/3
    sine = length(cross(x, y))
    theta = angle(sine, cosine)
    return cosine/3 + 2*(sine-theta*cosine)/(3*circle(PREC))


def decimal_energy(field, polygon):
    with localcontext() as ctx:
        ctx.prec = PREC
        atoms = [(n, D.from_float(w)) for n, w in collect(field)]
        if not atoms:
            return 0., 0.
        vec = [sum(direction(PREC, n)[j]*w for n, w in atoms) for j in range(3)]
        linear = dot(vec, vec)/3
        even = sum(u*v*(1 if a == b else 2)*even_product(a, b, polygon)
                   for i, (a, u) in enumerate(atoms) for b, v in atoms[i:])
        if min(linear, even) < 0:
            raise ArithmeticError("negative decimal energy")
        return float(linear), float(even)


def checked_energy(field, polygon):
    if polygon:
        # Keep this path independent of the angular residual evaluation.
        return decimal_energy(field, True)
    raw = energies(field)
    if not all(map(isfinite, raw)):
        raise ArithmeticError('non-finite angular energy')
    if raw[1] < 1e-10:
        fine = decimal_energy(field, False)
        if max(abs(x-y) for x, y in zip(raw, fine)) > 1e-13:
            raise ArithmeticError('small angular energy failed decimal verification')
        return fine
    return raw
