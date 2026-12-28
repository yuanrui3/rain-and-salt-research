"""Independent decimal reconstruction from the contribution of pair 30."""
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UNIT = D('1e-14')
TOL = D('1e-12')
COLUMNS = {'E': (0, 0), 'C': (1, 1), 'A': (2, 2), 'upper': (4, 3), 'lower': (3, 4)}


def values(s):
    x = D(s)
    step = D(10)**(x.adjusted()-11)/2
    return [(x-step)**2, (x+step)**2]


def lines(data, frost, name):
    a, b = COLUMNS[name]
    groups = []
    for arm, channel in [('both', a), ('main', b)]:
        without = values(data['omit30', frost, arm][channel])
        full = values(data['all', frost, arm][channel])
        group = [(v, 164*u-163*v) for v, u in product(without, full)]
        assert all(y > 0 for x, y in group)
        groups.append(group)
    return list(product(*groups))


def sign(group, p):
    assert 0 <= p <= 1/D(164)
    diff = [((1-p)*x+p*y).sqrt()-((1-p)*u+p*v).sqrt()
            for (x, y), (u, v) in group]
    return '+' if min(diff) > TOL else '-' if max(diff) < -TOL else '?'


def verify(path, output):
    raw = (ROOT/'results.txt').read_text().splitlines()
    data = {tuple(r[1:4]): r[4:] for r in map(str.split, raw)
            if r[0] == path and r[3] in ('main', 'both')}
    for frost in ('byte', 'continuous'):
        groups = {k: lines(data, frost, k) for k in COLUMNS}
        def signs(p):
            return ''.join(sign(g, p) for g in groups.values())
        assert next(output) == [path, frost, signs(D(0)), signs(1/D(164))]
        if frost == 'byte':
            assert signs(0) == signs(1/D(164)) == '+++++'
    text = (ROOT/'FrameShare.md').read_text()
    intervals = {}
    for name in ('upper', 'E', 'C', 'A', 'lower'):
        tag, key, first, last = next(output)
        assert (tag, key) == ('share', name)
        roots = []
        for (x, y), (u, v) in groups[key]:
            assert x < u and (163*x+y) > (163*u+v)
            roots.append((u-x)/(y-x-v+u))
        assert int(first)*UNIT <= min(roots) < (int(first)+1)*UNIT
        assert (int(last)-1)*UNIT < max(roots) <= int(last)*UNIT
        intervals[key] = min(roots), max(roots)
        assert f'| {int(first)*UNIT*100:.12f} | {int(last)*UNIT*100:.12f} |' in text
    for left, right, expected in [('E', 'C', '+--+-'), ('C', 'A', '++-+-')]:
        a, b = intervals[left][1], intervals[right][0]
        mid = (a+b)/2
        rounded = mid.quantize(UNIT)
        assert a < rounded < b
        words = ['Increase' if c == '+' else 'Decrease' for c in expected[:3]]
        assert f'| {rounded*100:.12f}% | ' + ' | '.join(words) + ' |' in text
        assert signs(mid) == signs(rounded) == expected
        assert next(output) == ['inside', left, right, str(int(rounded/UNIT)), expected, expected]


if __name__ == '__main__':
    with localcontext() as context:
        context.prec = 65
        rows = iter(map(str.split, (ROOT/'frame-share.txt').read_text().splitlines()))
        for label in ('direct', 'rotation'):
            verify(label, rows)
        assert next(rows, None) is None
