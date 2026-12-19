"""Exact two-frame grading at a registered material site."""
from fractions import Fraction as F
from itertools import combinations, product


def check(condition, name):
    if not condition:
        raise ValueError(name)


def lights():
    for r, z in ((F(12, 13), F(5, 13)), (F(4, 5), F(3, 5)), (F(3, 5), F(4, 5))):
        for tag, x, y in (('X', r, 0), ('Y+', 0, r), ('Y-', 0, -r)):
            check(x*x+y*y+z*z == 1, 'light')
            yield str(z)+tag, (y, z)


def render(light, model):
    y, z = light
    vals = []
    for sign in (1, -1):
        ny, nz = (0, 1) if model == 'N' else (F(sign*7, 25), F(24, 25))
        p = 4 if model == 'W' else 2
        dot = y*ny+z*nz
        q = (dot+nz)**2 / (2+2*z)
        value = (p+2)*dot*q**(p//2)/8
        check(ny*ny+nz*nz == 1 and dot > 0 and dot+nz > 0 and 0 < value < 1,
              'lobe domain')
        vals.append(value)
    return tuple(vals)


def mixed(current, previous, w):
    return tuple((1-w)*c+w*p for c, p in zip(current, previous))


def errors(now, prev, w):
    target = mixed(now['R'], prev['R'], w)
    def error(model):
        pred = mixed(now[model], prev[model], w)
        return sum(abs(x-y) for x, y in zip(pred, target))/2
    check(error('R') == 0, 'oracle')
    return error('N'), error('W')


def gap(scores):
    return scores[0]-scores[1]


def residuals(row):
    return tuple(a-b for k in ('N', 'W') for a, b in zip(row[k], row['R']))


def difference(r):
    return (abs(r[0])+abs(r[1])-abs(r[2])-abs(r[3]))/2


def sign(x):
    return (x > 0)-(x < 0)


def cuts(a, b, x, y):
    if x*y < 0:
        yield a+(b-a)*x/(x-y)


def partition(c, p):
    """D is affine between successive residual zeros."""
    points = {F(0), F(1)}
    for x, y in zip(c, p):
        points.update(cuts(F(0), F(1), x, y))
    grid = sorted(points)
    for a, b in zip(grid, grid[1:]):
        points.update(cuts(a, b, difference(mixed(c, p, a)),
                           difference(mixed(c, p, b))))
    return sorted(points)


def envelopes(r):
    """For two residuals, MAE is max(mean, -mean, half gap, -half gap)."""
    return tuple((s*r[i]+t*r[i+1])/2 for i in (0, 2)
                 for s, t in product((-1, 1), repeat=2))


def validate(c, p, grid, weights):
    # Independent partition by all intersections of the eight lines.
    u, v = envelopes(c), envelopes(p)
    checks = set(grid) | set(weights)
    for i, j in combinations(range(8), 2):
        lo, hi = u[i]-u[j], v[i]-v[j]
        if lo != hi:
            t = lo/(lo-hi)
            if 0 < t < 1:
                checks.add(t)
    nodes = sorted(checks)
    checks.update((a+b)/2 for a, b in zip(nodes, nodes[1:]))
    for w in checks:
        lines = mixed(u, v, w)
        d = max(lines[:4])-max(lines[4:])
        check(d == difference(mixed(c, p, w)), 'envelope')
        if w not in grid:
            a = max(x for x in grid if x < w)
            b = min(x for x in grid if x > w)
            left, right = (difference(mixed(c, p, x)) for x in (a, b))
            check(d*(b-a) == (b-w)*left+(w-a)*right, 'affinity')
            check(sign(d) == sign(difference(mixed(c, p, (a+b)/2))), 'sign')


def main():
    frames = {k: {m: render(light, m) for m in 'RNW'} for k, light in lights()}
    black = {m: (F(0), F(0)) for m in 'RNW'}
    weights = [F(i, 4) for i in range(4)]
    cases = list(product(frames, repeat=2))
    check(len(cases) == 81, 'design')
    gaps = {}
    reversal = {}
    same = []
    for i, j in cases:
        c, p = residuals(frames[i]), residuals(frames[j])
        grid = partition(c, p)
        validate(c, p, grid, weights)
        d0 = difference(c)
        for a, b in zip(grid, grid[1:]):
            if d0*difference(mixed(c, p, (a+b)/2)) < 0:
                reversal.setdefault((i, j), a)
        if (i, j) in reversal and d0*difference(p) > 0:
            same.append((i, j))
        for w in weights:
            d = gap(errors(frames[i], frames[j], w))
            check(d == difference(mixed(c, p, w)), 'sampled gap')
            check(i != j or d == d0, 'constant light')
            check(gap(errors(frames[i], black, w)) == (1-w)*d0, 'black')
            gaps[w, i, j] = sign(d)

    print('weight N W tie reversed currents_with_both')
    first = None
    for w in weights:
        signs = [gaps[w, i, j] for i, j in cases]
        flips = [(i, j) for i, j in cases if gaps[w, i, j]*gaps[0, i, j] < 0]
        both = sum({1, -1} <= {gaps[w, i, j] for j in frames} for i in frames)
        print(w, signs.count(-1), signs.count(1), signs.count(0), len(flips), both)
        if first is None and flips:
            first = (w, *flips[0])
    if first:
        w, i, j = first
        print('first w current prior raw_N raw_W filtered_N filtered_W')
        print(w, i, j, *errors(frames[i], frames[j], 0), *errors(frames[i], frames[j], w))
    else:
        print('no sampled reversal')
    print('continuous cases same_raw_winner', len(reversal), len(same))
    if same:
        i, j = same[0]
        print('first same-winner current prior onset', i, j, reversal[i, j])
    if reversal:
        key = min(reversal, key=reversal.get)
        print('infimum current prior', reversal[key], *key)
    else:
        print('no continuous reversal')


if __name__ == '__main__':
    main()
