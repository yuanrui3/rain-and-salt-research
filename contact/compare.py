"""Fixed wash time, one matched stamp intervention, separate support classes."""
from pathlib import Path
import sys
import numpy as np
import reference as ref

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'footprint'), str(ROOT/'lookup')]
import replay as f
import trial

TIMES = (2, 3, 7, 8, 10, 12, 13, 14, 16)
METHODS = ('neural', 'table', 'frozen', 'base', 'omitted')
EPS = 1e-12


def close(a, b):
    np.testing.assert_allclose(a, b, atol=EPS, rtol=0)


def matched(time):
    truth, appearance = ref.oracle(time)
    outside = np.array([not ref.inside(x, y) for x, y in ref.POINTS])
    np.testing.assert_array_equal(truth[0, outside], truth[1, outside])
    for parts in (1, 2, 4, 8):
        states = []
        for contact in (False, True):
            z, record = f.replay(False, contact, time, parts)
            assert record == (contact and 3 <= time < 16)
            states.append(z)
        np.testing.assert_array_equal(states, truth)
        np.testing.assert_array_equal(states[1]-states[0], truth[1]-truth[0])
    for z, target in zip(states, appearance, strict=True):
        close(f.evaluate(f.UV, z, 100, z > 0, mode='reference'), target)
    return np.stack(states), appearance


def render(states, method, table):
    result = []
    for z in states:
        if method == 'table':
            out = trial.lookup(f.UV, z, 100, z > 0, table)
        elif method == 'omitted':
            out = f.evaluate(f.UV, states[0], 100, z > 0, f.NET)
        else:
            out = f.evaluate(f.UV, z, 100, z > 0, f.NET, mode=method)
        close(np.linalg.norm(out[:, :3], axis=1), np.ones(len(z)))
        assert (out[z == 0] == [0., 0., 1., .09]).all()
        result.append(out)
    return np.stack(result)


def distances(delta):
    return np.stack([abs(delta[..., 3]), np.linalg.norm(delta[..., :3], axis=-1)], axis=-1)


def scores(prediction, target, masks):
    residual = prediction-target
    endpoint = distances(residual).mean(axis=(0, 1))
    action = distances((prediction[1]-prediction[0]) - (target[1]-target[0]))
    close(action, distances(residual[1]-residual[0]))
    assert (action[masks[2]] == 0).all()
    groups = [action[m].mean(0) if m.any() else None for m in masks]
    total = sum(m.sum()*v for m, v in zip(masks, groups, strict=True) if v is not None)
    close(action.mean(0), total/len(action))
    return endpoint, action, groups


def fmt(values):
    return 'NA NA' if values is None else ' '.join(f'{v:.9f}' for v in values)


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    np.testing.assert_array_equal(f.XY, ref.POINTS)
    table = trial.fit(*trial.training())
    rows, retained = [], {}
    print('Film (mm), stamp minus omission. R is the retained contact record.')
    print('s R mean_effect changed shared edge clear dropped_endpoint_MAE dropped_effect_MAE')
    for t in TIMES:
        states, target = matched(t)
        off, on = states
        effect = on-off
        shared = (off > 0) & (on > 0)
        edge = (off > 0) ^ (on > 0)
        clear = (off == 0) & (on == 0)
        masks = (shared, edge, clear)
        assert (effect >= 0).all() and (sum(m.astype(int) for m in masks) == 1).all()
        dropped = np.broadcast_to(off, states.shape)
        raw = abs(states-dropped).mean()
        signed = abs(effect-(dropped[1]-dropped[0])).mean()
        assert (signed == 0) == (t < 3 or t >= 14)
        print(t, int(3 <= t < 16), f'{effect.mean():.9f}', np.count_nonzero(effect),
              shared.sum(), edge.sum(), clear.sum(), f'{raw:.9f}', f'{signed:.9f}')
        for method in METHODS:
            pred = render(states, method, table)
            endpoint, action, groups = scores(pred, target, masks)
            if method == 'neural' and t in (8, 10):
                retained[t] = (shared & (effect != 0), action)
            if method == 'omitted':
                np.testing.assert_array_equal(pred[0], pred[1])
                if t == 12:
                    assert not shared.any() and signed > 0 and edge.any()
                    assert (action.mean(0) > EPS).all() and (action[~edge] == 0).all()
            if t < 3 or t >= 14:
                assert (action == 0).all()
            rows.append((t, method, fmt(endpoint), fmt(action.mean(0)), fmt(groups[0]), fmt(groups[1])))
    print('Each pair is roughness MAE then mean normal vector distance.')
    print('s method endpoints action_all action_shared action_edge')
    for row in rows:
        print(*row)
    common = retained[8][0] & retained[10][0]
    assert common.any()
    print('Fixed affected anchors with shared film at 8 and 10 seconds', common.sum())
    for t in (8, 10):
        print(t, 'neural action error', fmt(retained[t][1][common].mean(0)))
    print('PASS 72 state and record checks, scalar shading, support partitions and controls')


if __name__ == '__main__':
    main()
