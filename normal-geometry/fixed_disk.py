"""Sufficient rational certificates and common witnesses on a closed disk."""
from fractions import Fraction as F
from itertools import product
from math import comb


def value(matrix, point):
    a, b, c, d, e, f = matrix
    x, y = point
    return a*x*x+2*b*x*y+c*y*y+2*d*x+2*e*y+f


def stationary(matrix):
    a, b, c, d, e, _ = matrix
    det = a*c-b*b
    if a > 0 and det > 0:
        x, y = F(b*e-c*d, det), F(b*d-a*e, det)
        if x*x+y*y < 1:
            return x, y
    return None


def point(s, t):
    i, j = s
    return F(i*(1-t*t), 1+t*t), F(2*j*t, 1+t*t)


def coefficients(matrix, signs):
    a, b, c, d, e, f = matrix
    i, j = signs
    power = (a+2*i*d+f, 4*j*(i*b+e), -2*a+4*c+2*f,
             4*j*(e-i*b), a-2*i*d+f)
    return tuple(sum(F(power[k]*comb(m, k), comb(4, k)) for k in range(m+1))
                 for m in range(5))


def split(coefs):
    left, right = [], []
    while coefs:
        left.append(coefs[0])
        right.append(coefs[-1])
        coefs = tuple(F(x+y, 2) for x, y in zip(coefs, coefs[1:]))
    return tuple(left), tuple(reversed(right))


def quadrant(matrix, signs, depth=32, budget=4096):
    todo = [(coefficients(matrix, signs), F(0), F(1), 0)]
    visited = set()
    count, ok = 0, True
    while todo and count < budget:
        coef, low, high, level = todo.pop()
        count += 1
        mid = (low+high)/2
        visited.update((point(signs, low), point(signs, high), point(signs, mid)))
        if min(coef) > 0:
            continue
        if coef[0] <= 0 or coef[-1] <= 0 or level >= depth:
            ok = False
            continue
        left, right = split(coef)
        todo.extend(((right, mid, high, level+1), (left, low, mid, level+1)))
    return ok and not todo, count, visited


def classify(paths, margin, depth=32, budget=4096):
    if (not paths or any(len(m) != 6 for m in paths) or margin < 0
            or any(type(v) not in (F, int) for m in paths for v in (*m, margin))):
        raise ValueError('use exact matrix entries and a nonnegative rational margin')
    center = (F(0), F(0))
    interior, boundary = set(), set()
    proofs = []
    for path in paths:
        for sign in (1, -1):
            matrix = [sign*x for x in path]
            matrix[-1] -= margin
            p = stationary(matrix)
            if p is not None:
                interior.add(p)
            ok = p is None or value(matrix, p) > 0
            nodes = 0
            for signs in product((-1, 1), repeat=2):
                passed, count, tested = quadrant(matrix, signs, depth, budget)
                boundary.update(tested)
                nodes += count
                ok &= passed
            proofs.append((sign, ok, nodes))
    witnesses = {}
    for p in [center]+sorted(interior)+sorted(boundary):
        for sign in (1, -1):
            if sign not in witnesses and all(sign*value(m, p) > margin for m in paths):
                witnesses[sign] = p
    uniform = [s for s in (1, -1) if all(ok for sign, ok, _ in proofs if sign == s)]
    assert len(uniform) <= 1 and (not uniform or list(witnesses) == uniform)
    return uniform[0] if uniform else 0, witnesses, proofs
