"""Estimate sensitivity to the partition without changing the 164 storms."""
from contextlib import redirect_stdout
from io import StringIO

import numpy as np
from splits import assignments, base

study = base.study


def fit(x, ref, folds):
    estimated = np.full((2, len(x), 4, 2), np.nan)
    visits = np.zeros(estimated.shape[:2], int)
    for f in range(4):
        tr = np.flatnonzero(folds != f)
        va = np.flatnonzero(folds == f)
        assert not set(tr).intersection(va) and len(tr) + len(va) == len(x)
        phi = study.features(x, tr)
        train = study.features(x[tr], slice(None))
        study.close(phi[tr], train)
        target = np.tile(ref[tr], (1, 2, 1)) - x[tr, :, -2:]
        for a, arm in enumerate(base.ARMS):
            w, independent = study.audit_fit(train, target, arm)
            primary, other = (phi @ weights for weights in (w, independent))
            np.testing.assert_allclose(primary, other, rtol=0, atol=1e-9)
            q, r = (base.predict(x[..., -2:], delta) for delta in (primary, other))
            np.testing.assert_array_equal(base.S.packed(q), base.S.packed(r))
            estimated[a, va] = q[va]
            visits[a, va] += 1
    assert np.isfinite(estimated).all() and (visits == 1).all()
    return estimated


def original(scores):
    archive = (base.P/'influence.txt').read_text(encoding='ascii').splitlines()
    for name, row in zip(base.NAMES, scores, strict=True):
        fields, = [s.split() for s in archive if s.startswith(f'score {name} all 164 ')]
        np.testing.assert_allclose(row, np.array(fields[4:7], float), atol=1.01e-9, rtol=0)
        assert base.sign(row[2]) == fields[7]


def run():
    with redirect_stdout(StringIO()):
        x, folds, ref, _, _ = study.inputs()
    print('assignment digest channel main both difference direction')
    for k, labels, digest in assignments():
        if k == 0:
            np.testing.assert_array_equal(labels, folds)
        states = fit(x, ref, labels)
        if k in (0, 1, 32):
            with redirect_stdout(StringIO()):
                replay = study.crossfit(x, labels, ref)
            for arm, q in zip(base.ARMS, states, strict=True):
                np.testing.assert_allclose(q, replay[arm], rtol=0, atol=1e-9)
                np.testing.assert_array_equal(base.S.packed(q), base.S.packed(replay[arm]))
        scores = base.score(base.energies(states, ref))
        a, b = (base.separate(q, ref) for q in states)
        np.testing.assert_allclose(scores, np.column_stack([a, b, b-a]), rtol=0, atol=1.01e-9)
        assert list(map(base.sign, b-a)) == list(map(base.sign, scores[:, 2]))
        if k == 0:
            original(scores)
        for name, row in zip(base.NAMES, scores, strict=True):
            print(k, digest, name, *(f'{v:.16e}' for v in row), base.sign(row[2]))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
