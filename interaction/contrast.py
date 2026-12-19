"""Training-only difference of action contrasts on a fixed synthetic plane."""
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lookup'))
import trial

N = 512
STEPS = (2, 10, 60)


def inputs():
    records = []
    with (ROOT / 'finer.jsonl').open() as a, (ROOT / 'pairs.jsonl').open() as b:
        for i in range(N):
            arms = []
            for j in range(2):
                x, y = json.loads(next(a)), json.loads(next(b))
                assert x[:2] == [i, 'train'] and x[:4] == y[:4] and x[4][1] == y[4][1]
                initial, events = x[2:4]
                assert math.isfinite(initial) and np.shape(events) == (3, 6)
                assert np.isfinite(events).all()
                for seconds in [e[0] for e in events] + [180]:
                    assert seconds > 0 and all(seconds % s == 0 for s in STEPS)
                if j == 0:
                    start = initial
                    wet, cold, end = events
                    assert wet[1] > 0 > cold[1] and wet[5] > 0 and cold[5] == 0
                else:
                    assert start == initial and events == [cold, wet, end]
                arms.append([x[4][0], y[4][0], x[4][1]])
            records.append(arms)
    z = np.array(records, dtype=float)
    assert z.shape == (N, 2, 3, 3) and ((0 <= z) & (z <= 1)).all()
    return {step:z[:, :, k, 1:] for k, step in enumerate(STEPS)}


def interaction(x):
    return (x[:, 0, 1] - x[:, 0, 0]) - (x[:, 1, 1] - x[:, 1, 0])


def controls():
    a = np.array([[[1., 4.], [5., 8.]]])
    assert interaction(a).item() == 0
    a[0, 0, 1] += 2
    for p in (1, -1):
        for q in (1, -1):
            assert interaction(a[:, ::p, ::q]).item() == 2*p*q


def reference(uv, f, phase):
    # Independent scalar evaluation of the same synthetic material equation.
    waves = [(3.1, 1.7, .44), (-1.9, 5.7, -.32), (7.9, -2.3, .18), (6.4, 8.2, .26)]
    angles = [math.tau*(u*uv[0] + v*uv[1])+p for (u,v,_),p in zip(waves,phase)]
    h = sum(w*math.cos(t) for (_,_,w), t in zip(waves,angles))
    ridge = math.tanh(3.2*h + .9*(2*f-1))
    def slope(axis):
        s = sum(w*math.sin(t)*(u,v)[axis]/math.hypot(u,v) for (u,v,w),t in zip(waves,angles))
        return .14*f*max(-1.5, min(1.5, s*(.65 + .73*(1-ridge**2))))
    x, y = slope(0), slope(1)
    length = math.hypot(x, y, 1.)
    r = .68*ridge + .22*math.cos(angles[2])*math.sin(angles[0])
    return [x/length, y/length, 1./length, .09+.42*f+.16*f*r]


def audit(f, surface):
    coords = trial.pairs.coordinates()
    checks = []
    for i in range(N):
        phase = np.random.default_rng(100+i%4).uniform(0, math.tau, 4)
        arms = f[i].ravel()
        checks.append([[reference(uv, v, phase) for uv in coords[i%4][::63]] for v in arms])
        a, b, c, d = arms
        assert abs(math.fsum([b, c, -a, -d])-interaction(f[i:i+1])[0]) < 1e-12
    np.testing.assert_allclose(surface[:, :, :, ::63].reshape(N,4,2,4), checks, atol=1e-10, rtol=0)


def error(delta):
    return np.column_stack([abs(delta[..., 3]).mean(1),
                            np.linalg.norm(delta[..., :3], axis=-1).mean(1)])


def fmt(row):
    return ' '.join(f'{v:.8f}' for v in row)


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    controls()
    states = inputs()
    ids = np.arange(N)
    weights = trial.load_model()
    table = trial.fit(*trial.training())
    for seed, uv in enumerate(trial.pairs.coordinates(), 100):
        base = trial.evaluate(uv, 1., seed, 0., weights, 'base')
        np.testing.assert_array_equal(trial.lookup(uv, 1., seed, 0., table), base)
        np.testing.assert_array_equal(trial.evaluate(uv, 1., seed, 0., weights), base)
    scalar = {s:interaction(f) for s,f in states.items()}
    bound = np.maximum(1e-12, abs(scalar[10]-scalar[2]))
    pos, neg = (scalar[2] > bound).sum(), (scalar[2] < -bound).sum()
    print('512 training nights. Idle minus parked under wet-first minus cold-first.')
    print('Reference scalar positive, negative, unresolved:', pos, neg, N-pos-neg)
    print('Scalar MAE zero interaction, 10 s, 60 s:', fmt([abs(scalar[2]-v).mean()
                                                           for v in (0., scalar[10], scalar[60])]))
    print('Interaction errors: roughness MAE, mean normal vector distance')
    scores = {}
    for step, f in states.items():
        for mode in ('reference', 'neural', 'lookup'):
            y = (trial.table_surface(f, ids, table) if mode == 'lookup'
                 else trial.pairs.surface(f, ids, mode, weights))
            np.testing.assert_allclose(np.linalg.norm(y[..., :3], axis=-1), 1., atol=1e-12, rtol=0)
            delta = interaction(y)
            if mode == 'reference':
                audit(f, y)
                if step == 2:
                    target = delta
                    print('zero interaction', fmt(error(target).mean(0)))
            scores[step,mode] = e = error(delta-target)
            print(step, mode, fmt(e.mean(0)))
    samples = np.random.default_rng(82105).integers(N, size=(5000,N))
    for other in [(2,'lookup'), (60,'neural')]:
        diff = scores[2,'neural'] - scores[other]
        if other[0] == 60:
            diff = -diff
        lo,hi = np.quantile(diff[samples].mean(1), [.025,.975], axis=0)
        label = '2 neural minus 2 lookup' if other[0] == 2 else '60 neural minus 2 neural'
        print(label, 'mean', fmt(diff.mean(0)), 'lower', fmt(lo), 'upper', fmt(hi))
    print('PASS paired inputs, signed controls, scalar reference, unit normals and mask checks')


if __name__ == '__main__':
    main()
