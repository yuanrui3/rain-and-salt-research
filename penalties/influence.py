"""Describe where the released interaction-weight comparison changes direction."""
from collections import Counter
from itertools import product
from math import fsum
from pathlib import Path
from unittest.mock import patch

import numpy as np
import packing

audit = packing.audit
HERE = Path(__file__).resolve().parent
SIGNS = 'LTH'


def close(x, y, atol=1e-14):
    np.testing.assert_allclose(x, y, atol=atol, rtol=0, equal_nan=False)


def direction(delta):
    return 'L' if delta < -1e-9 else 'H' if delta > 1e-9 else 'T'


def predictions():
    # Observe the actual assignment passed to the fit, without changing it.
    original, captured = audit.study.crossfit, []

    def witness(x, folds, ref):
        captured.append(folds.copy())
        return original(x, folds, ref)

    source = audit.fixture()
    with patch.object(audit.study, 'crossfit', witness):
        trace = audit.record()
    audit.check(trace, source)
    folds, = captured
    seen = Counter()
    for i, events in enumerate(source[1][::2]):
        group = events[3, 2], events[1, 3] < 0
        assert folds[i] == seen[group] % 4
        seen[group] += 1
    assert len(seen) == 10 and list(np.bincount(folds)) == [45, 42, 39, 38]
    return folds, trace[2], trace[3]


def energy(field):
    assert field.shape[:2] == (164, 4) and np.isfinite(field).all()
    drift = packing.drift(field)
    result = np.sum(drift**2, axis=-1).mean(axis=1)
    # Group by history first, using scalar arithmetic for each pair.
    for pair, value in zip(field, result):
        terms = [((float(c)-float(a)) - (float(d)-float(b)))**2
                 for cells in zip(*pair) for a, b, c, d in zip(*cells)]
        assert abs(fsum(terms)/field.shape[2] - value) <= 1e-16
    return result


def collect(scores, images):
    expected = {}
    for line in (HERE/'weather.txt').read_text().splitlines():
        row = line.split()
        if row[:1] == ['modes'] and row[2] == 'ice':
            expected[row[1], 'ice'] = float(row[-1])
    for line in (HERE/'packing.txt').read_text().splitlines():
        row = line.split()
        if row[0] in ('both', 'main'):
            for tag, value in zip(('byte', 'continuous'), row[2:4]):
                expected[row[0], tag+'_'+row[1]] = float(value)
    data = {}
    for (arm, q, _, _), image in zip(scores, images[1:]):
        if arm not in ('main', 'both'):
            continue
        data[arm, 'ice'] = energy(np.maximum(-q[..., 0], 0)[..., None, None])
        for tag, field in zip(('byte', 'continuous'), packing.channels(q, image)):
            data[arm, tag+'_rough'] = energy(field[..., 3:4])
            data[arm, tag+'_normal'] = energy(field[..., :3])
    assert len(data) == 10
    for key, values in data.items():
        close(np.sqrt(values.mean()), expected[key], 1.01e-9)
    return data


def fmt(*xs):
    return ' '.join(f'{x:.11e}' for x in xs)


def counts(labels):
    return tuple(labels.count(s) for s in SIGNS)


def report(name, e, folds):
    assert e.shape == (164, 2)
    total = e.sum(axis=0)

    def score(group, values):
        a, b = np.sqrt(values.mean(axis=0))
        print('score', name, group, len(values), fmt(a, b, b-a), direction(b-a))
        return direction(b-a)

    pooled = score('all', e)
    kept = []
    sums = []
    for f in range(4):
        inside = e[folds == f]
        sums.append(inside.sum(axis=0))
        score('fold'+str(f), inside)
        rest = e[folds != f]
        close(rest.sum(axis=0) + sums[-1], total)
        kept.append(score('omit'+str(f), rest))
    close(np.sum(sums, axis=0), total)

    one = np.sqrt((total - e)/(len(e)-1))
    direct = np.array([np.sqrt(np.delete(e, i, axis=0).mean(axis=0))
                       for i in range(len(e))])
    close(one, direct)
    omitted = [direction(b-a) for a, b in one]
    assert omitted == [direction(b-a) for a, b in direct]
    delta = one[:, 1]-one[:, 0]
    print('omit_pair', name, *counts(omitted), fmt(min(delta), max(delta)))
    print('lost', name, len(omitted)-omitted.count(pooled), len(kept)-kept.count(pooled))

    change = e[:, 1] - e[:, 0]
    pos, neg = fsum(change[change > 0]), fsum(change[change < 0])
    close(pos + neg, total[1]-total[0])
    ordered = sorted(abs(change), reverse=True)
    mass = fsum(ordered)
    close(pos - neg, mass)
    shares = fmt(ordered[0]/mass, fsum(ordered[:5])/mass) if mass else 'undefined undefined'
    print('mass', name, fmt(pos, neg), shares)
    labels = [direction(b-a) for a, b in np.sqrt(e)]
    print('pairs', name, *counts(labels))
    return labels


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert ''.join(map(direction, [-2e-9, -1e-9, 0., 1e-9, 2e-9])) == 'LTTTH'
    folds, scores, images = predictions()
    data = collect(scores, images)
    print('score channel group pairs main_RMS both_RMS delta sign')
    print('omit_pair channel lower tie higher min_delta max_delta')
    print('lost channel pair_omissions fold_omissions')
    print('mass channel positive_sum negative_sum largest_share top_five_share')
    print('pairs channel lower tie higher')
    labels = {}
    for arm, name in data:
        if arm == 'main':
            energies = np.column_stack((data['main', name], data['both', name]))
            labels[name] = report(name, energies, folds)
    print('joint precision ice rough normal count')
    for tag in ('byte', 'continuous'):
        columns = [labels[key] for key in ('ice', tag+'_rough', tag+'_normal')]
        table = Counter(zip(*columns))
        assert sum(table.values()) == 164
        for i, column in enumerate(columns):
            for s in SIGNS:
                assert sum(n for key, n in table.items() if key[i] == s) == column.count(s)
        for key in product(SIGNS, repeat=3):
            print('joint', tag, *key, table[key])
        print('pattern', tag, table['L', 'H', 'H'], 'of', len(folds))
    print('PASS folds, energies, published RMS, exclusions, signed sums and joint counts')


if __name__ == '__main__':
    run()
