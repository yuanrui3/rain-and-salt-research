"""Two decimal evaluations of the uniform directional-lamp interaction."""
from collections import Counter
from decimal import Decimal as D, getcontext, localcontext
from functools import lru_cache
from itertools import combinations

from decimal_angles import angle, circle


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def length(a):
    return dot(a, a).sqrt()


def normalize(a):
    norm = length(a)
    if not norm.is_finite() or not norm:
        raise ValueError('invalid direction')
    return tuple(t/norm for t in a)


def projection(a, b, u, v):
    axis = cross(a, b)
    theta = angle(length(axis), dot(a, b))
    x = normalize(cross(axis, a))
    y = normalize(cross(b, axis))
    flux = (dot(u, a)*dot(v, x)+dot(v, a)*dot(u, x)
            +dot(u, b)*dot(v, y)+dot(v, b)*dot(u, y))
    return theta, flux


def bisectors(a, b, u, v):
    plus = tuple(x+y for x, y in zip(a, b))
    minus = tuple(x-y for x, y in zip(a, b))
    c, s = length(plus), length(minus)
    theta = 2*angle(s, c)
    flux = s/c*dot(plus, u)*dot(plus, v)-c/s*dot(minus, u)*dot(minus, v)
    return theta, flux


def kernel(u, v, h, method):
    walls = tuple(dict.fromkeys((u, v, h)))
    if len(walls) == 1:
        return D(1)/3
    pi = circle(getcontext().prec)
    area, boundary = 2*pi, D(0)
    mult = 2 if len(walls) == 2 else 1
    for a, b in combinations(walls, 2):
        if all(x == -y for x, y in zip(a, b)):
            return D(0)
        theta, flux = method(a, b, u, v)
        area -= mult*theta
        boundary += mult*flux
    return (2*area*dot(u, v)+boundary)/(12*pi)


@lru_cache(maxsize=65536)
def direction(prec, raw):
    if prec != getcontext().prec:
        raise ValueError('wrong precision')
    return normalize(tuple(D.from_float(float(x)) for x in raw))


@lru_cache(maxsize=65536)
def moment(prec, method, u, v, h):
    if prec != getcontext().prec:
        raise ValueError('wrong precision')
    return kernel(u, v, h, method)


def interaction(raw, method, prec, horizon=(0., 0., 1.)):
    """Return the signed sum's squared light response and squared chord drift."""
    if len(raw) != 4 or any(len(u) != 3 for u in raw):
        raise ValueError('need four three-vectors')
    with localcontext() as ctx:
        ctx.prec = prec
        h = direction(prec, tuple(horizon))
        weights = Counter()
        for vector, sign in zip(raw, (1, -1, -1, 1)):
            weights[direction(prec, tuple(vector))] += sign
        terms = sorted((u, w) for u, w in weights.items() if w)
        if not terms:
            return D(0), D(0)
        residual = [sum(u[j]*w for u, w in terms) for j in range(3)]
        total = D(0)
        for i, (u, a) in enumerate(terms):
            for v, b in terms[i:]:
                total += (1 if u == v else 2)*a*b*moment(prec, method, u, v, h)
        return total, dot(residual, residual)
