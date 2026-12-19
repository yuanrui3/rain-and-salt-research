"""Input ablation with matched exclusions and independently solved controls."""
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'forecast'))
import model
import study
import audit

MODES = ('Weather', 'Flag', 'WeatherFlag', 'WeatherFrost', 'Combined')


def close(x, y):
    np.testing.assert_allclose(x, y, atol=1e-8, rtol=0)


def paired_reduction(train, target, query):
    # A balanced pair makes the common and signed designs orthogonal.
    w = train[:,0,:19]
    u = query[:,0,:19]
    sigma = w.std(axis=0)
    sigma[sigma < 1e-10] = 1.
    u = (u-w.mean(0))/sigma
    w = (w-w.mean(0))/sigma
    fitted = []
    for sign in (1, -1):
        y = (target[:,0]+sign*target[:,1])/2
        if sign == 1:
            x, q = model.polynomial(w), model.polynomial(u)
        else:
            x = np.column_stack((w, np.ones(len(w))))
            q = np.column_stack((u, np.ones(len(u))))
        penalty = np.eye(x.shape[1])*.5
        if sign == 1:
            penalty[-1,-1] = 0.
        fitted.append(q @ np.linalg.solve(x.T @ x + penalty, x.T @ y))
    a, b = fitted
    return np.stack([a+b, a-b], axis=1)


def unclipped(x, y, q):
    mu, scale = x.mean(0), x.std(0)
    scale[scale < 1e-10] = 1.
    xx, qq = (model.polynomial((v-mu)/scale) for v in (x,q))
    penalty = np.eye(xx.shape[1])
    penalty[-1,-1] = 0.
    return qq @ np.linalg.solve(xx.T @ xx + penalty, xx.T @ y)


def forecast(step, y):
    w, arrival = study.inputs(step)
    assert np.array_equal(w[:,0], w[:,1])
    assert np.array_equal(study.FOLD, np.tile(np.repeat(range(4),4),32))
    levels, flags = model.encode(arrival, 'ordered', 5, None)
    source = 'finer.jsonl' if step == 2 else 'pairs.jsonl'
    canonical, z, endpoints, order = audit.read(HERE.parent/source)
    # Decode the forcing from WeatherFlag alone. Never read beyond the training prefix.
    with (HERE.parent/source).open() as stream:
        for x, sign in zip(canonical, order, strict=True):
            _, split, temp, blocks, _ = json.loads(next(stream))
            assert split == 'train' and temp == x[0] and sign in (-1, 1)
            wet, cold, end = x[1:].reshape(3, 6).tolist()
            recovered = [wet, cold, end] if sign == 1 else [cold, wet, end]
            assert recovered == blocks
    np.testing.assert_array_equal(y.reshape(-1,2), endpoints)
    predictions = {}
    for mode in MODES:
        weather = w if mode != 'Flag' else np.zeros_like(w)
        frost = levels if mode in ('Combined', 'WeatherFrost') else np.zeros_like(levels)
        bit = flags if mode in ('Flag', 'WeatherFlag', 'Combined') else np.zeros_like(flags)
        x = np.concatenate((weather, frost[...,None], bit[...,None]), axis=-1)
        # Reconstruct all inputs from chronological rows without using row parity.
        raw = np.column_stack((canonical, (np.minimum(np.floor(z*16),15)+.5)/16, order))
        if mode == 'Flag':
            raw[:,:19] = 0.
        if mode not in ('Combined', 'WeatherFrost'):
            raw[:,19] = 0.
        if mode in ('Weather', 'WeatherFrost'):
            raw[:,20] = 0.
        np.testing.assert_array_equal(x.reshape(-1,21),raw)
        predictions[mode] = np.full_like(y, np.nan)
        if mode == 'Combined':
            predictions['Swapped'] = np.full_like(y, np.nan)
        visits = np.zeros(len(y),int)
        for k in range(4):
            use = study.FOLD == k
            visits[use] += 1
            fit, held = x[~use], x[use]
            assert (len(fit), len(held)) == (384,128)
            a, b = fit.reshape(-1,21), y[~use].reshape(-1,2)
            tests = [mode]
            if mode == 'Combined':
                swapped = held.copy()
                swapped[:,:,20] *= -1
                held = np.concatenate((held,swapped))
                tests.append('Swapped')
            output = model.predict(a,b,held.reshape(-1,21)).reshape(len(tests),128,2,2)
            keep = np.repeat(use, 2)
            for name, result in zip(tests, output, strict=True):
                alternate = raw.copy()
                if name == 'Swapped':
                    alternate[keep,20] *= -1
                close(audit.solve(alternate,endpoints,~keep,keep),result.reshape(-1,2))
                predictions[name][use] = result
            if mode == 'Flag':
                mu = b.mean(0)
                signed = (a[:,20] @ b)/(len(b)+1)
                close(output[0], np.clip(mu+held[:,:,20,None]*signed,0,1))
            elif mode == 'WeatherFlag':
                direct = unclipped(a, b, held.reshape(-1,21)).reshape(-1,2,2)
                close(direct,paired_reduction(fit,y[~use],held))
                close(output[0],np.clip(direct,0,1))
        np.testing.assert_array_equal(visits,np.ones(len(y),int))
    assert all(np.isfinite(v).all() for v in predictions.values())
    np.testing.assert_allclose(predictions['Weather'][:,0], predictions['Weather'][:,1],
                               atol=1e-12, rtol=0)
    return predictions
