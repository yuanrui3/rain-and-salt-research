"""Refit the two frozen objectives after deleting one complete storm at a time."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

import numpy as np

import partition

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
P = ROOT/'penalties'
sys.path.insert(0, str(P))
import study
import verify_influence as independent

S = study.SURFACE
ARMS = ('main', 'both')
NAMES = ('ice', 'byte_rough', 'byte_normal', 'continuous_rough', 'continuous_normal')
IDS = np.arange(164)


def sign(x):
    return 'L' if x < -1e-9 else 'H' if x > 1e-9 else 'T'


def group_ids():
    _, events = study.obs.pond.generate('train')
    rows = []
    for a, b in zip(events[::2], events[1::2], strict=True):
        if a[3, 2] in (1440, 1920, 2400, 2880, 3360):
            np.testing.assert_array_equal(a, b[[0,2,1,3,4]])
            assert a[1, 8] > 0 and a[2, 8] == 0
            rows.append((int(a[3, 2]), a[1, 3] < 0))
    return np.array(partition.labels(rows))


def energies(states, ref):
    gate = np.tile(S.smooth((S.packed(ref)[..., 0]/255.-.04)/.90), (1,2))
    def squares(samples):
        v = (samples[:,2]-samples[:,3])-(samples[:,0]-samples[:,1])
        return (v*v).sum(axis=-1).mean(axis=-1)
    channels = []
    for q in states:
        depth = S.mm(q)
        result = [squares(depth[..., None, None])]
        raw = .85*q[..., 1]*S.smooth(depth/1.6)
        code = S.packed(q)[..., 2]
        np.testing.assert_array_equal(np.floor(raw*255+.5), code)
        for frost in (code/255., raw):
            material = S.material(frost, gate, 'neural')
            assert material.shape == (len(ref), 4, 16, 4)
            result.extend((squares(material[..., 3:]), squares(material[..., :3])))
        channels.append(np.stack(result, axis=1))
    return np.stack(channels, axis=2)


def score(values):
    assert values.shape[1:] == (5, 2) and np.isfinite(values).all()
    rms = np.sqrt(values.mean(axis=0))
    return np.column_stack((rms, rms[:,1]-rms[:,0]))


def baseline():
    # Reconstruct the earlier scores independently before removing any training row.
    capture = StringIO()
    with redirect_stdout(capture):
        independent.run()
    assert capture.getvalue() == (P/'exclusions.txt').read_text(encoding='ascii')
    with redirect_stdout(StringIO()):
        x, folds, ref, _, _ = study.inputs()
        fitted = study.crossfit(x, folds, ref)
    np.testing.assert_array_equal(folds, group_ids())
    initial = np.stack([fitted[arm] for arm in ARMS])
    energy = energies(initial, ref)
    base = score(energy)
    fixed = np.stack([score(energy[IDS != j]) for j in IDS])
    prior = (P/'influence.txt').read_text(encoding='ascii').splitlines()
    for k, name in enumerate(NAMES):
        row, = [r.split() for r in prior if r.startswith(f'score {name} all ')]
        np.testing.assert_allclose(base[k], np.array(row[4:7], float), rtol=0, atol=1.01e-9)
        assert sign(base[k,2]) == row[7]
        row, = [r.split() for r in prior if r.startswith(f'omit_pair {name} ')]
        directions = list(map(sign, fixed[:,k,2]))
        assert [str(directions.count(c)) for c in 'LTH'] == row[2:5]
        assert [i for i,v in enumerate(directions) if v != sign(base[k,2])] == (
            [30] if name.startswith('continuous') else [])
        np.testing.assert_allclose([fixed[:,k,2].min(), fixed[:,k,2].max()],
                                   np.array(row[5:], float), rtol=0, atol=1.01e-9)
    return x, folds, ref, initial, base, fixed


def predict(coarse, delta):
    out = coarse+delta
    out[...,1] = np.where(out[...,0] < 0, np.clip(out[...,1], 0, 1), 0)
    return out


def deletion(j, x, folds, ref, initial):
    keep = IDS != j
    splits = [(f, IDS[keep & (folds != f)], IDS[keep & (folds == f)]) for f in range(4)]
    partition.validate(folds, j, splits)
    result = np.full_like(initial, np.nan)
    visits = np.zeros(len(x), int)
    for f, train, test in splits:
        visits[test] += 1
        if f == folds[j]:
            result[:,test] = initial[:,test]
            continue
        # Only these rows enter means, deviations and regression targets.
        features = study.features(x, train)
        training = study.features(x[train], slice(None))
        study.close(features[train], training)
        target = np.tile(ref[train], (1,2,1))-x[train,:,-2:]
        for i, arm in enumerate(ARMS):
            coef, alt = study.audit_fit(training, target, arm)
            for ids in (train, test):
                a, b = (features[ids] @ w for w in (coef, alt))
                np.testing.assert_allclose(a, b, rtol=0, atol=1e-9)
                p, q = (predict(x[ids,:,-2:], change) for change in (a, b))
                np.testing.assert_array_equal(S.packed(p), S.packed(q))
                if ids is test:
                    result[i,test] = p
    np.testing.assert_array_equal(visits, keep.astype(int))
    assert np.isnan(result[:,j]).all() and np.isfinite(result[:,keep]).all()
    return result[:,keep]


def rebuild(j, x, folds, ref, predicted, rms):
    # Physically drop the rows before handing the arrays to the original routine.
    inputs = [np.delete(arr, j, axis=0) for arr in (x, folds, ref)]
    with redirect_stdout(StringIO()):
        other = study.crossfit(*inputs)
    for i, arm in enumerate(ARMS):
        q = other[arm]
        np.testing.assert_allclose(q, predicted[i], atol=1e-9, rtol=0)
        np.testing.assert_array_equal(S.packed(q), S.packed(predicted[i]))
        values = separate(q, inputs[2])
        np.testing.assert_allclose(values, rms[:,i], atol=1.01e-9, rtol=0)
        if i == 0:
            lower = values
        else:
            assert list(map(sign, values-lower)) == list(map(sign, rms[:,2]))


def separate(q, ref):
    # Resolve one cell at a time and aggregate by storm before taking the root.
    def rms(field):
        difference = (field[:,2]-field[:,0])-(field[:,3]-field[:,1])
        return np.linalg.norm(difference)/np.sqrt(len(q)*field.shape[2])
    depth = np.maximum(-q[...,0], 0.)
    values = [rms(depth[...,None,None])]
    gate = S.smooth((S.packed(ref)[...,0]/255.-.04)/.90)
    t = np.clip(depth/1.6, 0., 1.)
    fraction = .85*q[...,1]*t*t*(3-2*t)
    for frost in (np.floor(255*fraction+.5)/255., fraction):
        field = np.stack([S.material(frost[:,c], gate[:,c%2], 'neural')
                          for c in range(4)], axis=1)
        values.extend([rms(field[...,3:]), rms(field[...,:3])])
    return np.asarray(values)


def run():
    x, folds, ref, initial, base, fixed = baseline()
    repeats = {0, 30, 163}.union(np.flatnonzero(folds == f)[0] for f in range(4))
    print('index fold channel all_main all_both all_D fixed_main fixed_both fixed_D '
          'full_main full_both full_D score_change fit_change fixed_sign full_sign')
    for j in IDS:
        states = deletion(j, x, folds, ref, initial)
        full = score(energies(states, ref[IDS != j]))
        if j in repeats:
            rebuild(j, x, folds, ref, states, full)
        for name, a, b, c in zip(NAMES, base, fixed[j], full, strict=True):
            values = [*a, *b, *c, b[2]-a[2], c[2]-b[2]]
            print(j, folds[j], name, *(f'{v:.16e}' for v in values), sign(b[2]), sign(c[2]))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
