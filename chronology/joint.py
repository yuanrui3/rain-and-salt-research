"""Paired refits. Both replays use the same signs from the finer reference."""
import numpy as np
from predict import HERE, study, forecast, audit

ARMS = ('WeatherFlag', 'Combined')
CLASSES = ('positive', 'negative', 'unresolved')
SIGNS = (1, -1, 0)


def direction(x, tol=1e-12):
    assert np.isfinite(x).all()
    return np.where(abs(x) <= tol, 0, np.sign(x)).astype(int)


def independent(step, arm, y):
    path = HERE.parent / ('finer.jsonl' if step == 2 else 'pairs.jsonl')
    w, frost, target, order = audit.read(path)
    np.testing.assert_array_equal(y.reshape(-1, 2), target)
    level = (np.clip((16*frost).astype(int), 0, 15)+0.5)/16
    x = np.column_stack((w, level if arm == 'Combined' else np.zeros_like(level), order))
    out = np.full_like(target, np.nan)
    group = (np.arange(len(x)) % 32)//8
    for fold in range(4):
        out[group == fold] = audit.solve(x, target, group != fold, group == fold)
    wet, cold = out[::2], out[1::2]
    return direction((wet[:, 1]-cold[:, 1]) - (wet[:, 0]-cold[:, 0]))


def table(a, b, left, right):
    assert a.ndim == b.ndim == 1 and len(a) == len(b) == sum(left) == sum(right)
    counts = np.array([[((a == x) & (b == y)).sum() for y in SIGNS] for x in SIGNS])
    np.testing.assert_array_equal(counts.sum(1), left)
    np.testing.assert_array_equal(counts.sum(0), right)
    n = len(a)
    for i in (0, 1):
        p, q = int(left[i]), int(right[i])
        possible = [j for j in range(n+1) if min(p-j, q-j, n-p-q+j) >= 0]
        assert counts[i, i] in possible
    return counts


def run():
    published = [s.split() for s in (HERE/'results.txt').read_text().splitlines()]
    def margin(key, label):
        step, mode = key
        row, = [r for r in published if r[:4] == ['class', str(step), mode, label]]
        return list(map(int, row[4:7]))

    states = study.base.inputs()
    effect = study.base.interaction
    ref = effect(states[2])
    group = direction(ref, np.maximum(1e-12, abs(ref-effect(states[10]))))
    signs = {}
    for step in (2, 10):
        pred = forecast(step, states[step])
        for mode in ARMS:
            a = direction(effect(pred[mode]))
            np.testing.assert_array_equal(a, independent(step, mode, states[step]))
            signs[step, mode] = a
    pairs = [((2, m), (10, m)) for m in ARMS]
    pairs += [((s, ARMS[0]), (s, ARMS[1])) for s in (2, 10)]
    print('from_step from_arm to_step to_arm group ++ +- +0 -+ -- -0 0+ 0- 00')
    for left, right in pairs:
        for code, label in zip(SIGNS, CLASSES, strict=True):
            mask = group == code
            counts = table(signs[left][mask], signs[right][mask],
                           margin(left, label), margin(right, label))
            print(*left, *right, label, *counts.flat)


if __name__ == '__main__':
    run()
