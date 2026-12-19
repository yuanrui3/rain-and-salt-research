"""Exhaustive timing control on four invented lights, using rational arithmetic."""

from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product

from paired import solve
from timing import estimate


def require(value):
    if not value:
        raise AssertionError('timing test failed')


def infer(values):
    # Independent inversion from sums and differences.
    a, b, c, d = map(F, values)
    p = 4*(b-a)/(3*(a+b))
    q = 4*(d-c)/(3*(c+d))
    ok = a+b == c+d and max(abs(p), abs(q)) <= 1
    result = solve([(x, x) for x in values], ((-1, 1),)*2)[2]
    require((result is not None) == ok)
    if not ok:
        return 'rejected', None
    require(result[1] == ((a+b)/8, p, q))
    return ('tilted' if p or q else 'flat'), (p, q)


def assign(order, times):
    return tuple(times[order.index(i)] for i in range(4))


def affine(t, i):
    return 13 + 7*i + (5-i)*t


def integral(t, w, sign):
    # Directly integrate 64 + 2t ± t²/2 over the shutter.
    def antiderivative(x):
        return 64*x + x*x + sign*x**3/6
    if not w:
        return 64 + 2*t + sign*F(t*t, 2)
    return (antiderivative(t+F(w, 2))-antiderivative(t-F(w, 2)))/w


def curvature_check(s, r, u, v):
    for sign in (-1, 1):
        x, y = integral(s, u, sign), integral(r, v, sign)
        value, bound = estimate((s, u, x), (r, v, y))
        require(value-64 == sign*bound)
        require(estimate((3*s+8, 3*u, x), (3*r+8, 3*v, y), 8, F(1, 9))
                == (value, bound))
    # Simpson weights integrate constants, linear and quadratic terms exactly.
    moments = []
    for degree in range(3):
        left = sum(w*(s+i*F(u, 2))**degree for i, w in ((-1, 1), (0, 4), (1, 1)))
        right = sum(w*(r+i*F(v, 2))**degree for i, w in ((-1, 1), (0, 4), (1, 1)))
        moments.append((r*left-s*right)/(6*(r-s)))
    require(moments == [1, 0, 2*bound])
    return bound


def sweeps():
    early = (-7, -5, -3, -1)
    late = (1, 3, 5, 7)
    counts = {k: Counter() for k in ('single', 'average', 'interpolated')}
    first = None
    for order in permutations(range(4)):
        readings = tuple(32+t for t in assign(order, early))
        label, tilt = infer(readings)
        counts['single'][label] += 1
        counts['single']['exact'] += readings == (32,)*4
        if tilt is not None and first is None:
            first = order, readings, tilt
        avg, interp = [], []
        for i, (s, r) in enumerate(zip(early, assign(order, late))):
            avg.append(32+F(s+r, 2))
            interp.append(estimate((s, 0, 32+s), (r, 0, 32+r))[0])
            require(estimate((s, 2, affine(s, i)), (r, 2, affine(r, i)), curvature=0)
                    == (affine(0, i), 0))
        for name, series in [('average', avg), ('interpolated', interp)]:
            counts[name][infer(series)[0]] += 1
            counts[name]['exact'] += series == [32]*4
    for name, c in counts.items():
        require(sum(c[k] for k in ('rejected', 'tilted', 'flat')) == 24)
        print(name, 'rejected', c['rejected'], 'tilted', c['tilted'],
              'flat', c['flat'], 'exact', c['exact'])
    require(counts['interpolated']['exact'] == 24)
    if first is not None:
        order, readings, tilt = first
        print('first accepted', order, readings, 'slopes', *tilt)

    for width in (0, 2):
        costs = {}
        for order in permutations(range(4)):
            bounds = [curvature_check(s, r, width, width)
                      for s, r in zip(early, assign(order, late))]
            costs[order] = max(bounds), sum(bounds)
        for index, name in enumerate(('worst', 'total')):
            scores = [c[index] for c in costs.values()]
            print('width', width, name, 'min', min(scores), 'ties', scores.count(min(scores)),
                  'max', max(scores), 'ties', scores.count(max(scores)))
        for name, o in [('repeat', (0, 1, 2, 3)), ('reverse', (3, 2, 1, 0))]:
            print(name, 'worst', costs[o][0], 'total', costs[o][1])
        print('orders with both minima', sum(all(v[i] == min(c[i] for c in costs.values())
                                                for i in (0, 1)) for v in costs.values()))
    for s, r in product(early, late):
        curvature_check(s, r, F(1, 2), F(3, 2))


def invalid():
    a, b = (-1, 0, 3), (1, 0, 3)
    bad = [(a, None), (a, a), (b, a), (a, b, 1), (a, b, -1), (a, b, 0, -1),
           (a, (1, -1, 3)), ((-1, -2, 3), b), (a, (1, 0)), (a, (1, 0, None)),
           (a, b, True), (a, b, float('nan'))]
    for args in bad:
        try:
            estimate(*args)
        except ValueError:
            continue
        raise AssertionError('accepted invalid exposures')
    print('invalid rejected', len(bad))


if __name__ == '__main__':
    sweeps()
    invalid()
