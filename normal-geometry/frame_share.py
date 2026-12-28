"""Enclose crossings over pair weights using rational arithmetic on the archive."""
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from itertools import pairwise

FIELDS = {'E': (0, 0), 'C': (1, 1), 'A': (2, 2), 'upper': (4, 3), 'lower': (3, 4)}


def interval(token):
    x = Decimal(token)
    half = F(10)**x.as_tuple().exponent/2
    assert F(x) > half
    return (F(x)-half)**2, (F(x)+half)**2


def order(x, y):
    # Compare sqrt(x) - sqrt(y) to epsilon using exact rational operations.
    eps = F(1, 10**12)
    def larger(a, b):
        d = a-b-eps**2
        return d > 0 and d*d > 4*b*eps**2
    if larger(x[0], y[1]):
        return '+'
    if larger(y[0], x[1]):
        return '-'
    return '?'


def evaluate(rows, frost):
    ends = {}
    roots = {}
    for key, (i, j) in FIELDS.items():
        a, b = [(rows[s, frost, 'both'][i], rows[s, frost, 'main'][j])
                for s in ('omit30', 'all')]
        ends[key] = (a, b)
        signs = ''.join(order(*q) for q in (a, b))
        if signs == '++':
            continue
        assert signs == '-+'
        crossing = []
        for k in (0, 1):
            left, right = (x[k]-y[1-k] for x, y in (a, b))
            assert left < 0 < right
            crossing.append(-left/(right-left))
        roots[key] = min(crossing), max(crossing)
    return ends, roots


def witness(ends, t):
    def interpolate(x, y):
        return [(1-t)*a+t*b for a, b in zip(x, y, strict=True)]
    return ''.join(order(interpolate(x, u), interpolate(y, v))
                   for (x, y), (u, v) in ends.values())


def run():
    lines = Path(__file__).with_name('results.txt').read_text().splitlines()[1:]
    for path in ('direct', 'rotation'):
        rows = {tuple(r[1:4]): list(map(interval, r[4:])) for r in map(str.split, lines)
                if r[0] == path and r[3] in ('both', 'main')}
        assert len(rows) == 8
        for frost in ('byte', 'continuous'):
            ends, roots = evaluate(rows, frost)
            print(path, frost, witness(ends, 0), witness(ends, 1))
            for key in sorted(roots, key=roots.get):
                a, b = roots[key]
                print('share', key, int(a*10**14/164), -(-b*10**14//164))
            for left, right in pairwise(sorted(roots.keys() & set('ECA'), key=roots.get)):
                a, b = roots[left][1], roots[right][0]
                if a >= b:
                    print('overlap', left, right)
                else:
                    t = (a+b)/2
                    units = round(t*10**14/164)
                    rounded = F(units*164, 10**14)
                    print('inside', left, right, units, witness(ends, t), witness(ends, rounded))


if __name__ == '__main__':
    run()
