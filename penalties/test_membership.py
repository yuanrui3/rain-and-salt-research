"""Reconstruct six comparisons by input, without relying on pair indices."""
from itertools import combinations
from math import fsum, hypot
from unittest.mock import patch
import accuracy_transfer as previous
from membership import CONDITIONS, distribution, summary, replay


def fixtures():
    keys = tuple((i, bytes([i]), b'w') for i in range(9))
    def groups(sets):
        return {c: {k: 'LLHHHH' if j in keep else 'TTTTTT' for j, k in enumerate(keys)}
                for c, keep in zip(CONDITIONS, sets, strict=True)}
    a, b, c = set(range(5)), set(range(4, 9)), set(range(1, 6))
    for sets, union, shared in [([a]*4, 5, 5), ([a, a, a, c], 6, 4),
                                ([a, b, {0, 1, 2, 3, 5}, a], 9, 0),
                                ([set()]*4, 0, 0)]:
        result = summary(distribution(groups(sets), keys))
        assert result == ([len(x) for x in sets],
                          [len(x & y) for x, y in combinations(sets, 2)], union, shared)
    for fault in range(4):
        g = groups([a]*4)
        expected = keys
        arm = g[CONDITIONS[2]]
        if fault == 0:
            del arm[keys[0]]
        elif fault == 1:
            expected = (*keys[:-1], (8, *keys[0][1:]))
            g = {k: dict(zip(expected, row.values(), strict=True)) for k, row in g.items()}
        elif fault == 2:
            g[CONDITIONS[2]] = dict(reversed(list(arm.items())))
        else:
            arm[8, b'other', b'w'] = arm.pop(keys[8])
        try:
            distribution(g, expected)
        except ValueError:
            continue
        raise AssertionError(fault)


def scores(q, ref, field, target):
    def ice(pair):
        return max(-float(pair[0, 0]), 0.)-max(-float(pair[1, 0]), 0.)
    d = [ice(q[j:j+2])-ice(ref[j:j+2]) for j in (0, 2)]
    drift, error = [], []
    for cols in ((3,), (0, 1, 2)):
        changes, distances = [], []
        for site in range(16):
            residuals = []
            for j in (0, 2):
                def residual(k, channel):
                    return float(field[k, site, channel])-float(target[k, site, channel])
                r = []
                for channel in cols:
                    r.append(residual(j, channel)-residual(j+1, channel))
                distances.append(hypot(*r))
                residuals.append(r)
            changes.extend(x-y for x, y in zip(*residuals))
        drift.append(hypot(*changes)/4)
        error.append(fsum(distances)/32)
    return [abs(d[1]-d[0]), fsum(map(abs, d))/2, *drift, *error]


def verify():
    fixtures()
    measure = previous.measure
    z, w = measure.replay.fixture()
    calls = []
    original = measure.measure
    def record():
        calls.append(original())
        return calls[-1]
    with patch.object(measure, 'measure', record):
        groups, counts = replay()
    (ref, _, target, cases), = calls
    index = {(x.tobytes(), y.tobytes()): j for j, (x, y) in enumerate(zip(
        z.reshape(164, 2, -1), w.reshape(164, 2, -1), strict=True))}
    assert len(index) == 164
    sets = []
    for condition in CONDITIONS:
        keep = set()
        for (_, x, y), expected in reversed(list(groups[condition].items())):
            i = index[x, y]
            arms = []
            for model in ('main', 'both'):
                q, _, _, fields = cases[model]
                arms.append(scores(q[i], ref[i], fields[condition][0][i], target[i]))
            delta = [hi-lo for lo, hi in zip(*arms)]
            assert ''.join('H' if d > 1e-9 else 'L' if d < -1e-9 else 'T' for d in delta) == expected
            if max(delta[:2]) < -1e-9 and min(delta[2:]) > 1e-9:
                keep.add((x, y))
        sets.append(keep)
    assert len(set.intersection(*sets)) == len(set.union(*sets)) == 5
    assert counts == (159, *([0]*14), 5)
    from pathlib import Path
    text = Path(__file__).with_name('Membership.md').read_text()
    table = {}
    for line in text.splitlines():
        if line.startswith(('| 0', '| 1')):
            a, b, c, d = map(str.strip, line.strip('|').split('|'))
            assert a not in table and c not in table and a != c
            table.update({a: int(b), c: int(d)})
    assert table == {format(i, '04b'): n for i, n in enumerate(counts)}
    print('PASS 3936 directions, four set controls and four key faults')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
