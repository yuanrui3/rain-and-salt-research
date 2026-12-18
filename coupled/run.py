"""Frozen synthetic coupling test. See Plan.md for estimands and interpretation."""
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'materials'))
from ice import evaluate, load_model

STATES = ('finer', 'fine', 'coarse', 'unordered', 'ordered', 'stream')
MODES = ('base', 'procedural', 'neural')
MEASURES = ('idle roughness MAE', 'idle normal degrees', 'order error', 'action error')


def coordinates():
    rng = np.random.default_rng(8261)
    cells = np.indices((8, 8)).reshape(2, -1).T
    return [(cells + rng.random((64, 2))) / 8 for _ in range(4)]


def surface(f, ids, mode, weights):
    # Axes are independent night, order, parked/idle, uv, channels.
    assert f.shape == (len(ids), 2, 2)
    out = np.empty((*f.shape, 64, 4))
    for offset, uv in enumerate(coordinates()):
        j = ids % 4 == offset
        values = f[j].ravel()
        block = evaluate(np.tile(uv, (len(values), 1)),
                         np.repeat(values, 64), 100 + offset, 1., weights, mode)
        out[j] = block.reshape(j.sum(), 2, 2, 64, 4)
    assert np.isfinite(out).all() and (out[..., 3] >= 0).all() and (out[..., 3] <= 1).all()
    np.testing.assert_allclose(np.linalg.norm(out[..., :3], axis=-1), 1., atol=1e-12, rtol=0)
    return out


def errors(pred, true):
    # Take contrasts pointwise before absolute values and averaging.
    e = pred[..., 3] - true[..., 3]
    normal_distance = np.linalg.norm(pred[:, :, 1, :, :3] - true[:, :, 1, :, :3], axis=-1)
    angle = np.degrees(2 * np.arcsin(np.clip(.5 * normal_distance, 0., 1.)))
    return np.column_stack((abs(e[:, :, 1]).mean(axis=(1, 2)),
                            angle.mean(axis=(1, 2)),
                            abs(e[:, 0, 1] - e[:, 1, 1]).mean(axis=1),
                            abs(e[:, :, 1] - e[:, :, 0]).mean(axis=(1, 2))))


def check(weights):
    for i, uv in enumerate(coordinates(), 100):
        for frost, mask in ((0., 1.), (1., 0.), (.5, 0.)):
            base = evaluate(uv, frost, i, mask, weights, 'base')
            for mode in MODES[1:]:
                np.testing.assert_array_equal(evaluate(uv, frost, i, mask, weights, mode), base)
    # Check axis assignment and absence of sign cancellation.
    y = np.zeros((2, 2, 2, 64, 4))
    y[..., 2] = 1.
    p = y.copy()
    p[:, 0, 1, :32, 3] = .4
    p[:, 1, 1, 32:, 3] = .4
    np.testing.assert_allclose(errors(p, y), [[.2, 0, .4, .2]] * 2)


def run(data):
    np.testing.assert_array_equal(data['group'], np.repeat(np.arange(768), 2))
    np.testing.assert_array_equal(data['wet_first'], np.tile([True, False], 768))
    np.testing.assert_array_equal(data['split'], np.repeat(['train', 'test', 'longer'], [1024, 256, 256]))
    model = load_model()
    check(model)
    print('Synthetic calibration. All errors lower is better. Two-second state + analytic response as target.')
    print('PASS mask, full melt, unit test of signed contrasts, paired rows and split membership.')
    for split in ('test', 'longer'):
        sel = data['split'] == split
        ids = data['group'][sel][::2]
        inputs = {s: data[s][sel, 1:].reshape(128, 2, 2) for s in STATES}
        truth = surface(inputs['finer'], ids, 'reference', model)
        print(f'\n{split}: {len(ids)} pairs, 64 points per surface, 4 fixed surfaces')
        print('state      material    ', '  '.join(MEASURES))
        result = {}
        for name in STATES:
            for mode in MODES:
                sample = surface(inputs[name], ids, mode, model)
                if name == 'unordered':
                    np.testing.assert_allclose(sample[:, 0], sample[:, 1], rtol=0, atol=1e-12)
                result[name, mode] = e = errors(sample, truth)
                print(f'{name:10} {mode:11}', '  '.join(f'{v:12.7f}' for v in e.mean(0)))
        ix = np.random.default_rng(5517).integers(0, len(ids), (5000, len(ids)))
        for a, b in ((('stream', 'neural'), ('coarse', 'neural')),
                     (('finer', 'neural'), ('finer', 'procedural'))):
            d = result[a] - result[b]
            lo, hi = np.quantile(d[ix].mean(axis=1), [.025, .975], axis=0)
            print(f"{'/'.join(a)} minus {'/'.join(b)}. Negative favors first. 95% paired intervals.")
            for label, mean, left, right in zip(MEASURES, d.mean(0), lo, hi):
                print(f'  {label:20} {mean:+.7f} [{left:+.7f}, {right:+.7f}]')
    print('PASS unordered control produced zero order contrast throughout both splits.')


if __name__ == '__main__':
    with np.load(HERE.parent / 'dynamics' / 'predictions.npz', allow_pickle=False) as data:
        run(data)
