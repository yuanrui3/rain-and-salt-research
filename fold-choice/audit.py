"""Replay every partition with the original full cross-fit and pair-level fields."""
from collections import Counter
from contextlib import redirect_stdout
import hashlib
from io import StringIO
from math import fsum, sqrt
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'penalties'))
import study
from verify_influence import fields, sign


def replay():
    with redirect_stdout(StringIO()):
        x, original, ref, _, _ = study.inputs()
    _, records = study.obs.pond.generate('train')
    # Derive the same strata from the reverse (dry-first) histories.
    strata = [(e[3, 2]/60, e[2, 3] < 0) for e in records[1::2]
              if e[3, 2]/60 in (24, 32, 40, 48, 56)]
    assert len(strata) == 164 and len(set(strata)) == 10
    lines = (HERE/'scores.txt').read_text().splitlines()[1:]
    assert len(lines) == 165
    summary = (HERE/'summary.txt').read_text().splitlines()[1:]
    assert len(summary) == 7
    results = {}
    for k in range(33):
        order = list(range(len(strata)))
        if k:
            order.sort(key=lambda j: hashlib.sha256(
                b'rain-fold-%d-%d' % (k, j)).digest())
        # Deal original labels in index order rather than cycling new ones.
        labels = np.full_like(original, -1)
        for value in set(strata):
            receivers = [j for j in order if strata[j] == value]
            senders = sorted(receivers)
            labels[receivers] = original[senders]
        assert np.all(labels >= 0)
        fingerprint = hashlib.sha256(bytes(labels.tolist())).hexdigest()
        with redirect_stdout(StringIO()):
            states = study.crossfit(x, labels, ref)
        lower, higher = (fields(states[arm], ref) for arm in ('main', 'both'))
        deltas = {}
        for name, row in zip(lower, lines[5*k:5*k+5], strict=True):
            number, digest, channel, left, right, delta, flag = row.split()
            assert (int(number), digest, channel) == (k, fingerprint, name)
            a, b = [sqrt(fsum(t*t for t in v[name])/164) for v in (lower, higher)]
            np.testing.assert_allclose([a, b, b-a], list(map(float, (left, right, delta))),
                                       atol=1.01e-9, rtol=0)
            assert sign(b-a) == flag
            deltas[name] = b-a
        if k:
            results[k] = deltas
    for ch, line in zip(lower, summary[:5], strict=True):
        label, *tokens = line.split()
        assert label == ch
        values = sorted(row[ch] for row in results.values())
        counts = Counter(map(sign, values))
        assert list(map(int, tokens[:3])) == [counts[t] for t in 'LTH']
        np.testing.assert_allclose([values[0], (values[15]+values[16])/2, values[-1]],
                                   list(map(float, tokens[3:])), rtol=0, atol=1.01e-9)
    for prefix, line in zip(('byte', 'continuous'), summary[5:], strict=True):
        ids = [k for k, d in results.items() if d['ice'] < -1e-9
               and min(d[prefix+'_normal'], d[prefix+'_rough']) > 1e-9]
        assert line.split() == ['joint', prefix, str(len(ids)), 'of', '32', 'ids', *map(str, ids)]
    print('PASS reverse histories, 33 original cross-fits, 165 RMS comparisons and seven summaries')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    replay()
