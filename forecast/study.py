"""Fold-excluded frost forecasts with a common weather description."""
import json
from pathlib import Path
import sys
import numpy as np
from model import controls, thresholds, independent, encode, predict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'interaction'))
import contrast as base

IDS = np.arange(512)
FOLD = (IDS//4) % 4
NAMES = ('collisions','endpoint','response','interaction','roughness','normal')
EPS = 1e-10


def inputs(step):
    path = ROOT / ('finer.jsonl' if step == 2 else 'pairs.jsonl')
    rows, arrival = [], []
    with path.open() as f:
        for i in IDS:
            wet, cold = json.loads(next(f)), json.loads(next(f))
            assert wet[:2] == cold[:2] == [i, 'train']
            assert wet[2] == cold[2] and wet[3] == [cold[3][1],cold[3][0],cold[3][2]]
            rows.append([wet[2], *np.ravel(wet[3])])
            arrival.append([wet[4][0][0], cold[4][0][0]])
    return np.repeat(np.asarray(rows)[:,None,:], 2, axis=1), np.asarray(arrival)


def forecast(weather, z, y, mode, bits):
    out = np.full_like(y, np.nan)
    same = np.zeros(len(z), dtype=bool)
    visits = np.zeros(len(z), dtype=int)
    sizes = []
    for k in range(4):
        test = FOLD == k
        fit = ~test
        assert fit.sum() == 384 and np.all(np.bincount(IDS[test]%4) == 32)
        visits[test] += 1
        cuts = None
        if mode == 'adaptive':
            cuts, n = thresholds(z[fit], bits)
            alt, m = independent(z[fit], bits)
            assert n == m and len(cuts) == 2**bits-1
            np.testing.assert_array_equal(cuts, alt)
            sizes.append(n)
        value, flag = encode(z, mode, bits, cuts)
        x = np.concatenate((weather, value[...,None], flag[...,None]), axis=-1)
        tied = np.all(x[:,0] == x[:,1], axis=1)
        if mode == 'adaptive':
            assert np.all(~tied[fit] | (z[fit,0] == z[fit,1]))
        if mode in ('ordered', 'full'):
            assert not tied.any()
        same[test] = tied[test]
        train = x[fit].reshape(-1, 21)
        query = x[test].reshape(-1, 21)
        out[test] = predict(train, y[fit].reshape(-1,2), query).reshape(-1,2,2)
    assert np.all(visits == 1) and np.isfinite(out).all()
    np.testing.assert_allclose(out[same,0], out[same,1], atol=EPS, rtol=0)
    if sizes:
        print('greedy', bits, *sizes, 'threshold bytes per fit', cuts.nbytes)
    return out, same


def response(x):
    return x[:,:,1]-x[:,:,0]


def material(z, mode):
    result = base.trial.pairs.surface(z, IDS, mode, None)
    assert np.max(abs(np.linalg.norm(result[..., :3], axis=-1)-1.)) < 1e-12
    return result


def assess(y, ref, pred, same):
    assert y.shape == pred.shape == (512,2,2)
    delta = response(pred)-response(y)
    effect = base.interaction(pred)-base.interaction(y)
    mr = response(material(pred, 'neural'))-response(ref)
    rough = abs(mr[...,3]).mean(axis=(0,2))
    normal = np.linalg.norm(mr[...,:3], axis=-1).mean(axis=(0,2))
    floor = abs(base.interaction(y)[same]).sum()/(2*len(y))
    assert np.all(abs(delta[same]).mean(axis=1)+EPS >= abs(base.interaction(y)[same])/2)
    assert abs(delta).mean()+EPS >= floor
    row = np.array([same.sum(),abs(y-pred).mean(),abs(delta).mean(),
                    abs(effect).mean(),rough.mean(),normal.mean()])
    detail = np.r_[floor,rough,normal]
    return row, detail


def compare(candidate, uniform):
    failures = []
    for name, diff in zip(NAMES, candidate-uniform, strict=True):
        if (diff > EPS if name == 'endpoint' else diff >= -EPS):
            failures.append(name)
    return failures


def show(step, name, row, detail):
    print(step, name, int(row[0]), *(f'{x:.10f}' for x in np.r_[row[1:],detail]))


def main():
    controls()
    states = base.inputs()
    old = (ROOT/'memory/results.txt').read_text().splitlines()
    print('step code', *NAMES, 'bound rough_wet rough_cold normal_wet normal_cold')
    for step in (2, 10):
        y = states[step]
        weather, z = inputs(step)
        assert z.shape == (512,2) and np.all((z >= 0) & (z <= 1))
        ref = material(y, 'reference')
        base.audit(y, ref)
        equal = z[:,0] == z[:,1]
        assert not equal.any()
        for name, pred in [('true',y), ('persist',np.repeat(z[:,:,None],2,axis=2))]:
            show(step, name, *assess(y, ref, pred, equal))
        for mode in ('exact','full'):
            show(step, mode, *assess(y, ref, *forecast(weather,z,y,mode,None)))
        for bits in (5,8):
            for mode in ('uniform','adaptive','ordered'):
                pred, same = forecast(weather,z,y,mode,bits)
                row, detail = assess(y,ref,pred,same)
                show(step, mode+str(bits), row, detail)
                if mode == 'uniform':
                    uniform = row
                    if bits == 8:
                        expected = next(s.split() for s in old if s.startswith(f'{step} 8 '))
                        assert int(expected[2]) == same.sum()
                        assert abs(detail[0]-float(expected[4])) < 5.01e-11
                else:
                    failed = compare(row, uniform)
                    print('failed', step, mode+str(bits), *(failed or ['none']))
    print('PASS folds, threshold checks, augmented solves, collision bounds and material probes')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
