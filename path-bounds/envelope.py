"""Exact outer bounds conditional on the floating point state predictions."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

from synthetic import A, ONE, interval

PRIOR = Path(__file__).resolve().parents[1]/'drift-terms'
NAMES = ('C2', 'S2', 'squares', 'cross', 'D2')
TOL = F(1, 10**14)
ARMS = ('main', 'both')
GROUPS = {'all': tuple(range(164)), 'omit30': tuple(i for i in range(164) if i != 30),
          'only30': (30,)}


def energy(c, total):
    s = total-c
    return c*c, s*s, c*c+s*s, 2*c*s, total*total


def extrema(low, high, total):
    assert low <= high
    candidates = {low, high}
    for x in (F(0), total, total/2):
        if low < x < high:
            candidates.add(x)
    return tuple((min(col), max(col)) for col in
                 zip(*(energy(x, total) for x in candidates)))


def completed(low, high, total):
    # Independent extrema using distances to each vertex.
    def distance(p):
        near = max(F(0), low-p, p-high)
        far = max(abs(low-p), abs(high-p))
        return near**2, far**2

    a, b = distance(total/2)
    base = total**2/2
    return (distance(F(0)), distance(total),
            (base+2*a, base+2*b), (base-2*b, base-2*a), (2*base, 2*base))


def orders(path):
    # Independent increments. Use the factorized polynomial across saturation.
    (x, r), (y, t) = path
    a, b = sorted((x, y))
    if a >= 1:
        slope = F(0)
    elif b > 1:
        slope = (1-a)**2*(1+2*a)/(b-a)
    else:
        slope = 3*(a+b)-2*(a*a+a*b+b*b)

    def rime(z):
        return F(1) if z >= 1 else 3*z**2-2*z**3

    return ((slope*r, rime(y)), (slope*t, rime(x)))


def independent(w, d, masks):
    m, n = masks
    a, b = [[y-x for x, y in zip(*path)] for path in (w, d)]
    def dot(g, u):
        return g[0]*u[0]+g[1]*u[1]

    # Exchange the two gradients to recover the crossed response.
    totals, values = set(), []
    for g, h in product(orders(w), orders(d)):
        total = A*(m*dot(g, a)-n*dot(h, b))
        totals.add(total)
        crossed = A*(n*dot(h, a)-m*dot(g, b))
        values.append((total+crossed)/2)
    assert len(totals) == 1
    return min(values), max(values), totals.pop()


def contains(bounds, values, tol):
    assert len(bounds) == len(values) == len(NAMES)
    for (low, high), x in zip(bounds, values):
        assert low-tol <= x <= high+tol, (low, x, high)


def checked(w, d, masks):
    low, high, total = interval(w, d, masks)
    assert (low, high, total) == independent(w, d, masks)
    reverse = -high, -low, -total
    assert interval(d, w, masks[::-1]) == reverse
    assert interval(w[::-1], d[::-1], masks) == reverse
    bounds = extrema(low, high, total)
    assert bounds == completed(low, high, total)
    return low, high, total, bounds


def rows(estimates, mask):
    from test_terms import parts, coordinates, segment

    assert estimates.shape == (164, 4, 2) and mask.shape == (164, 2)
    result = {'open': [], 'gated': []}
    for cells, weights in zip(estimates, mask):
        states = [(max(-x, 0.)/1.6, r) for x, r in cells.tolist()]
        assert all(x >= 0 and 0 <= r <= 1 for x, r in states)
        p, v, q, z = [tuple(map(F, pair)) for pair in states]
        w, d = (p, q), (v, z)
        for label, coverage in [('open', ONE), ('gated', tuple(map(F, weights.tolist())))]:
            assert all(0 <= x <= 1 for x in coverage)
            low, high, total, bounds = checked(w, d, coverage)
            for method in (coordinates, segment):
                c, s, direct = parts((states[0], states[2]), (states[1], states[3]),
                                     tuple(map(float, coverage)), method)
                assert float(low)-1e-12 <= c <= float(high)+1e-12
                assert abs(direct-float(total)) <= 1e-12
                assert abs(s-float(total)+c) <= 1e-12
                contains(bounds, energy(F(c), F(direct)), TOL)
            result[label].append(bounds)
    return result


def average(data, indices):
    return tuple(tuple(sum(data[i][j][k] for i in indices)/len(indices)
                       for k in range(2)) for j in range(len(NAMES)))


def subtract(high, low):
    return tuple((a-d, b-c) for (a, b), (c, d) in zip(high, low))


def sign(limits):
    lo, hi = limits
    assert lo <= hi
    return 'positive' if lo > TOL else 'negative' if hi < -TOL else 'unresolved'


def earlier():
    results = {}
    for line in (PRIOR/'results.txt').read_text(encoding='ascii').splitlines()[1:]:
        if line.startswith('decision '):
            continue
        gate, method, group, fit, *values = line.split()
        c, s, cross, total = map(F, values)
        key = gate, method, group, fit
        assert key not in results
        results[key] = (c, s, c+s, cross, total)
    assert len(results) == 36
    return results


def report():
    sys.path.insert(0, str(PRIOR))
    from measure import predictions

    estimates, mask = predictions()
    data = {fit: rows(estimates[fit], mask) for fit in ARMS}
    prior = earlier()
    lines = ['coverage subset fit term lower upper sign']
    for gate in ('open', 'gated'):
        table = {}
        for group, ids in GROUPS.items():
            bounds = {fit: average(data[fit][gate], ids) for fit in ARMS}
            bounds['difference'] = subtract(bounds['both'], bounds['main'])
            table[group] = bounds
            for fit, terms in bounds.items():
                for method in ('axes', 'segment'):
                    contains(terms, prior[gate, method, group, fit], TOL)
                for name, pair in zip(NAMES, terms):
                    lines.append(' '.join([gate, group, fit, name,
                                           *(f'{float(v):.12e}' for v in pair), sign(pair)]))
        for fit in (*ARMS, 'difference'):
            for full, rest, one in zip(*(table[group][fit] for group in GROUPS)):
                assert all(164*x == 163*y+z for x, y, z in zip(full, rest, one))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report(), end='')
