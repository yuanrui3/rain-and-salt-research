"""Separate calculation of pair counts and reversals on the fixed predictions."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from math import fsum, sqrt
from pathlib import Path

import numpy as np

import study

S = study.SURFACE


def fields(q, ref):
    # Reverse the summation order by contracting over the four cells first.
    def rms(x):
        delta = np.einsum('b,ibsc->isc', [1., -1., -1., 1.], x)
        return np.linalg.norm(delta.reshape(164, -1), axis=1)/sqrt(x.shape[2])

    ice = S.mm(q)
    values = {'ice': rms(ice[:, :, None, None])}
    mask = S.smooth((S.packed(ref)[..., 0]/255 - .04)/.90)
    byte = S.packed(q)[..., 2]/255.
    raw = .85*q[..., 1]*S.smooth(ice/1.6)
    for label, frost in [('byte', byte), ('continuous', raw)]:
        # Use separate calls per cell, independently repeating the reference mask.
        m = np.stack([S.material(frost[:, j], mask[:, j % 2], 'neural')
                      for j in range(4)], axis=1)
        values[label+'_rough'] = rms(m[..., 3:])
        values[label+'_normal'] = rms(m[..., :3])
    return values


def sign(x):
    return 'T' if abs(x) <= 1e-9 else ('L' if x < 0 else 'H')


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with redirect_stdout(StringIO()):
        x, folds, ref, _, _ = study.inputs()
        estimates = study.crossfit(x, folds, ref)
    a, b = (fields(estimates[arm], ref) for arm in ('main', 'both'))
    report = Path(__file__).with_name('influence.txt').read_text().splitlines()

    def row(*key):
        found, = [r[len(key):] for r in map(str.split, report) if tuple(r[:len(key)]) == key]
        return found

    def near(actual, tokens):
        np.testing.assert_allclose(actual, list(map(float, tokens)), atol=1e-14, rtol=1e-9)

    directions = {}
    reversed_at = {}
    for name in a:
        def score(indices):
            vals = [sqrt(fsum(v[i]**2 for i in indices)/len(indices)) for v in (a[name], b[name])]
            return [*vals, vals[1]-vals[0]]

        ids = set(range(164))
        groups = {'all': ids}
        for f in range(4):
            part = set(np.flatnonzero(folds == f))
            groups['fold'+str(f)] = part
            groups['omit'+str(f)] = ids-part
        for group, keep in groups.items():
            expected = row('score', name, group)
            vals = score(keep)
            assert int(expected[0]) == len(keep) and sign(vals[-1]) == expected[-1]
            near(vals, expected[1:4])

        delta = [score(ids-{i})[-1] for i in range(164)]
        pooled = sign(score(ids)[-1])
        reversed_at[name] = [i for i, d in enumerate(delta) if sign(d) != pooled]
        lost = sum(sign(score(groups['omit'+str(f)])[-1]) != pooled for f in range(4))
        assert row('lost', name) == [str(len(reversed_at[name])), str(lost)]
        expected = row('omit_pair', name)
        near([min(delta), max(delta)], expected[3:])
        labels = list(map(sign, b[name]-a[name]))
        directions[name] = labels
        for values, counts in [(labels, row('pairs', name)), (list(map(sign, delta)), expected[:3])]:
            assert [str(values.count(c)) for c in 'LTH'] == counts

        change = (b[name]-a[name])*(b[name]+a[name])
        mag = np.sort(np.abs(change))
        near([np.maximum(change, 0).sum(), np.minimum(change, 0).sum(),
              mag[-1]/mag.sum(), mag[-5:].sum()/mag.sum()], row('mass', name))

    for tag in ('byte', 'continuous'):
        counts = Counter(zip(directions['ice'], directions[tag+'_rough'], directions[tag+'_normal']))
        for key in product('LTH', repeat=3):
            assert row('joint', tag, *key) == [str(counts[key])]
        assert row('pattern', tag) == [str(counts['L', 'H', 'H']), 'of', '164']
    print('PASS 45 score rows, 820 pair omissions, 54 joint cells and concentration shares')
    # Additional post hoc check after observing one reversal per continuous channel.
    for name, removed in reversed_at.items():
        for i in removed:
            print('changed direction omitting', name, 'zero-based pair', i, 'fold', folds[i])


if __name__ == '__main__':
    run()
