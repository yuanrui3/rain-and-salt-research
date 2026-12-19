"""Two update schedules per weather order. Only the original training fixture."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / d) for d in ('transition', 'shelter', 'integration')]
import rollout as pond
import check as surface
from audit import propagate

ATOL = 1e-12


def close(a, b):
    np.testing.assert_allclose(a, b, atol=ATOL, rtol=0)


def solver(step):
    return lambda z, event: pond.advance(z, event, step)


def pair_runs(start, events, update):
    return np.stack([pond.rollout(start, events, update, n) for n in (1, 8)])


def scalar_check(start, events, fine):
    for i in (0, 127, 256, 511):
        for j in (2*i, 2*i+1):
            z = start[j]
            for k, block in enumerate(events[j], 1):
                z = propagate(z, np.delete(block, 1), block[1])
                np.testing.assert_allclose(z, fine[j, k], rtol=0, atol=1e-10)


def gap(x):
    # Branch dimension follows the schedule dimension.
    return x[:, ::2] - x[:, 1::2]


def rms(x):
    return np.sqrt(np.mean(np.sum(x*x, axis=-1)))


def components(pred, target):
    # [schedule, branch, sample, channel], one common reference per branch.
    assert pred.shape == (2, *target.shape) and target.shape[0] == 1024
    err = pred - target
    avg = (err[:, ::2]+err[:, 1::2])/2
    effect = gap(err)/2
    b, h = avg.mean(0), effect.mean(0)
    s, i = (avg[1]-avg[0])/2, (effect[1]-effect[0])/2
    values = np.array([rms(x) for x in (b, h, s, i)])
    b2, h2, s2, i2 = values**2
    close(rms(err)**2, values @ values)
    close(rms(gap(pred)-gap(target[None]))**2, 4*(h2+i2))
    close(rms(pred[1]-pred[0])**2, 4*(s2+i2))
    direct = gap(pred)
    drift = rms(direct[1]-direct[0])
    close(drift, 4*values[3])
    return (*values, drift)


def fmt(values):
    return ' '.join('NA' if v is None else f'{v:.9f}' for v in values)


def support_mean(error, mask):
    return error[mask].mean() if mask.any() else None


def endpoint(name, truth, finer, runs):
    x, y = surface.mm(truth), surface.mm(finer)
    obs = surface.packed(truth).astype(float)/255
    gate = surface.smooth((obs[:, 0]-.04)/.90)
    target = surface.material(obs[:, 2], gate, 'reference')
    active = gate > 0
    both = active[::2] & active[1::2]
    one = active[::2] ^ active[1::2]
    clear = ~(both | one)
    quiet = abs(pond.gap(x)) <= .02
    print(name, 'pairs', len(quiet), 'near-ties', quiet.sum(), 'shared', both.sum(),
          'one', one.sum(), 'clear', clear.sum())
    print('Mixed-target control, thickness RMS disagreement, order RMS disagreement',
          fmt([rms((y-x)[:, None]), rms((pond.gap(y)-pond.gap(x))[:, None])]))
    print('method calls thickness_MAE order_MAE near_MAE order_MAE_2s false missed')
    detail, materials, packing = [], [], []
    for method, states in runs.items():
        ice = surface.mm(states)
        result = components(ice[:, :, None, None], x[:, None, None])
        check = components(ice[:, :, None, None], y[:, None, None])
        close(result[2:], check[2:])
        detail.append((method, 'thickness', result))
        for n, q in zip((1, 8), ice, strict=True):
            error = abs(pond.gap(q)-pond.gap(x))
            print(method, n, fmt([abs(q-x).mean(), error.mean(), support_mean(error, quiet),
                                  abs(pond.gap(q)-pond.gap(y)).mean()]),
                  ((q > .2) & (x == 0)).sum(), ((q == 0) & (x > .2)).sum())
        frost = surface.packed(states)[..., 2]
        changed = frost[0] != frost[1]
        packing.append((method, changed.sum(), (changed & ~active).sum()))
        pred = np.stack([surface.material(f/255., gate, 'neural') for f in frost])
        close(np.linalg.norm(pred[..., :3], axis=-1), 1.)
        for channel, cols in (('roughness', slice(3, 4)), ('normal', slice(3))):
            data, ref = pred[..., cols], target[..., cols]
            values = components(data, ref)
            detail.append((method, channel, values))
            error = np.linalg.norm(gap(data)-gap(ref[None]), axis=-1)
            assert (error[:, clear] == 0).all()
            for n, d in zip((1, 8), error, strict=True):
                materials.append((method, n, channel, d.mean(), support_mean(d, both),
                                  support_mean(d, one)))
        if method in ('target', 'step60', 'limit'):
            close(result[2:], 0.)
            assert not changed.any()
            np.testing.assert_array_equal(pred[0], pred[1])
    print('method channel RMS_B RMS_H RMS_S RMS_I RMS_order_drift')
    for method, channel, values in detail:
        print(method, channel, fmt(values))
    print('method calls channel order_error_all shared one')
    for method, n, channel, *values in materials:
        print(method, n, channel, fmt(values))
    print('method changed_frost_bytes changed_under_closed_gate')
    for row in packing:
        print(*row)


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    start, events = pond.generate('train')
    assert events.shape == (1024, 5, 11)
    assert (events[..., 2] % 480 == 0).all()
    fine = pond.rollout(start, events, solver(2))
    scalar_check(start, events, fine)
    methods = {'target': solver(10), 'step60': solver(60), 'limit': solver(0),
               'coarse': solver(3600), 'learned': pond.fit(start, events)}
    traces = {key: pair_runs(start, events, fn) for key, fn in methods.items()}
    for key in ('target', 'step60', 'limit'):
        close(*traces[key])
    print('Training only. Calls per constant block. Distances in mm for thickness.')
    for k, name in ((4, 'common'), (5, 'washout')):
        endpoint(name, traces['target'][0, :, k], fine[:, k],
                 {key: trace[:, :, k] for key, trace in traces.items()})
    print('PASS scalar recurrence, aligned clocks, three loss identities and common references')


if __name__ == '__main__':
    main()
