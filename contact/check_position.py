"""Rebuild each patch from event maps and check every ambiguity witness."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

import numpy as np
from compare import f
from position_elimination import width


def snapshots():
    start = np.array([f.replay(False, action, 8, 1)[0] for action in (False, True)])*256
    assert np.all(start == start.astype(int))
    start = start.astype(int)
    end0 = start - 9*((f.Y >= 0) & (f.X > 0))
    end1 = start - 8*((f.Y >= 0) & (f.X <= 0))
    for z in (end0, end1):
        assert np.all(z >= 0) and np.array_equal(z > 0, start > 0)
        assert np.array_equal(z[1]-z[0], start[1]-start[0])
        assert list(map(int, z.sum(axis=1))) == [637*8, 1477*8]
    # The entire path is affine since neither endpoint clips any initially wet site.
    table = {}
    for x in range(-7, 8):
        mask = (f.X >= x-1) & (f.X <= x+1) & (f.Y >= 2) & (f.Y <= 4)
        assert mask.sum() == 9
        table[x] = [Q(int(z[1, mask].sum()), 9) for z in (start, end0, end1)]
    return table


def specification(table, x, e, mode):
    models = {}
    for a, b in product(range(-1, 2), repeat=2):
        if mode != 'moved' and a != b:
            continue
        if mode == 'located' and b != 0:
            continue
        initial = table[x+a][0]
        _, left, right = table[x+b]
        if mode in ('change', 'moved'):
            report = [(initial-left, left-right, 2*e)]
        else:
            report = [(left, right-left, e)]
            if mode == 'levels':
                report.insert(0, (initial, 0, e))
        models[a, b] = report
    return models


def audit(path):
    table = snapshots()
    from position import patch
    for x, (initial, end0, end1) in table.items():
        assert patch(x) == (initial, end0, end1-end0)
    data, counts = {}, {}
    for line in path.read_text().splitlines():
        tag, error, *fields = line.split()
        e = Q(error)
        if tag == 'counts':
            a, b, *ns = fields
            key = e, a, b
            assert key not in counts
            counts[key] = list(map(int, ns))
            continue
        assert tag == 'case'
        centre, mode, size, i, j, k, l, first, second, *values = fields
        x, d, t, u = int(centre), Q(size), Q(first), Q(second)
        obs = list(map(Q, values))
        models = specification(table, x, e, mode)
        assert 0 <= t <= 1 and 0 <= u <= 1 and d == abs(t-u)
        assert d == width(list(models.values()))
        if mode == 'located':
            slope = abs(table[x][2]-table[x][1])
            assert d == (min(1, 2*e/slope) if slope else 1)
        for r, s, h in ((int(i), int(j), t), (int(k), int(l), u)):
            assert (r, s) in models
            before = table[x+r][0]
            after = (1-h)*table[x+s][1] + h*table[x+s][2]
            if mode in ('change', 'moved'):
                delta, = obs
                offset = (delta - before + after)/2
                assert abs(offset) <= e and (before+offset)-(after-offset) == delta
            else:
                exact = [before, after] if mode == 'levels' else [after]
                assert all(abs(p-q) <= e for p, q in zip(obs, exact, strict=True))
        assert (e, x, mode) not in data
        data[e, x, mode] = d

    errors = (0, Q(1, 4), 1, 4)
    centres = range(-6, 7)
    modes = ('moved', 'located', 'change', 'final', 'levels')
    assert set(data) == set(product(errors, centres, modes))
    pairs = (('levels', 'change'), ('levels', 'final'), ('change', 'final'),
             ('located', 'final'), ('moved', 'final'), ('moved', 'change'))
    assert set(counts) == {(e, x, y) for e in errors for x, y in pairs}
    for e, a, b in counts:
        tally = [0, 0, 0]
        for x in centres:
            diff = data[e, x, a] - data[e, x, b]
            tally[1 + (diff > 0) - (diff < 0)] += 1
        assert counts[e, a, b] == tally
    print('PASS all 260 diameters, both explanations per report and comparison counts')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit(Path(__file__).with_name('position.txt'))
