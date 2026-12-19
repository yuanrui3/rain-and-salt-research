"""Training-only test of preview policy, supported durations and short calls."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'subdivision'))
from compare import pond, surface, solver, propagate, close

PRIMARY = (24, 32, 40, 48, 56)
SECONDARY = (64, 128)


def fmt(*x):
    return ' '.join(f'{v:.10f}' for v in x)


def rms(x):
    return np.sqrt(np.mean(x*x))


def block(events, duration):
    copy = events.copy()
    copy[:, 2] = duration
    return copy


def references(z, e):
    ten = solver(10)(z, e)
    two = solver(2)(z, e)
    checked = 0
    for duration in PRIMARY + SECONDARY:
        ids = np.flatnonzero(e[::2, 2] == duration*60)
        assert len(ids) > 1
        for k in (ids[0], ids[-1]):
            for i in (2*k, 2*k+1):
                expected = propagate(z[i], np.delete(e[i], 1), e[i, 1])
                np.testing.assert_allclose(two[i], expected, rtol=0, atol=1e-10)
                checked += 1
    assert checked == 28
    return ten, two


def contrast(a):
    return a[::2] - a[1::2]


def order_change(a, b):
    return rms(contrast(surface.mm(b))-contrast(surface.mm(a)))


def physical(q, ten, two):
    x, target = surface.mm(q), surface.mm(ten)
    return (abs(x-target).mean(), abs(contrast(x)-contrast(target)).mean(),
            abs(contrast(x)-contrast(surface.mm(two))).mean())


def material(q, gate, mode='neural'):
    frost = surface.packed(q)[:, 2] / 255.
    channels = surface.material(frost, gate, mode)
    close(np.linalg.norm(channels[:, :, :3], axis=-1), 1.)
    return contrast(channels)


def policy(update, z, e, at, commit):
    assert np.all((at > 0) & (at < e[:, 2]))
    remaining = e[:, 2]-at if commit else e[:, 2]
    for d in (at, remaining):
        assert ((d % 480 == 0) & (d <= 3600)).all()
    mid = update(z, block(e, at))
    return mid, update(mid if commit else z, block(e, remaining))


def observe(z, e, ten, two, methods):
    t = e[:, 2]
    early = np.full_like(t, 480.)
    late = t-early
    gate = surface.smooth((surface.packed(ten)[:, 0]/255.-.04)/.90)
    counts = (gate > 0).reshape(-1, 2).sum(1)
    target = material(ten, gate, 'reference')
    print('Preview pairs', len(t)//2, 'both one neither', *(int((counts == k).sum()) for k in (2, 1, 0)))
    print('By common minutes', *(f'{d}={int((t == d*60).sum())//2}' for d in PRIMARY))
    print('method policy time endpoint_MAE order_MAE order_MAE_2s rough_error normal_error')
    rows = []
    for name, update in methods.items():
        direct = update(z, e)
        views = {}
        for commit, label in ((False, 'read'), (True, 'commit')):
            outcomes = []
            for time, at in (('early', early), ('late', late)):
                mid, q = policy(update, z, e, at, commit)
                if not commit:
                    views[time] = mid
                    close(direct, q)
                else:
                    close(mid, views[time])
                    close(q, update(views[time], block(e, t-at)))
                if name == 'limit':
                    close(direct, q)
                mat = material(q, gate)
                error = mat-target
                normal = np.linalg.norm(error[:, :, :3], axis=-1).mean()
                print(name, label, time, fmt(*physical(q, ten, two), abs(error[:, :, 3]).mean(), normal))
                outcomes.append((q, mat))
            (a, x), (b, y) = outcomes
            delta = y-x
            changed = surface.packed(a)[:, 2] != surface.packed(b)[:, 2]
            rows.append((name, label, fmt(rms(surface.mm(a)-surface.mm(b)), order_change(a, b),
                         rms(delta[:, :, 3]), rms(np.linalg.norm(delta[:, :, :3], axis=-1))),
                         changed.sum(), (changed & (gate == 0)).sum()))
    print('Early vs late RMS. method policy thickness order rough_order normal_order changed closed')
    for row in rows:
        print(*row)


def on_grid(z, e, ten, two, methods):
    print('Unequal work. minutes pairs method order_RMS_change order_MAE_1 order_MAE_8 MAE_2s_1 MAE_2s_8')
    for name, update in methods.items():
        one = update(z, e)
        eight = pond.rollout(z, e[:, None, :], update, subdivisions=8)[:, -1]
        expanded = np.repeat(block(e, e[:, 2]/8)[:, None, :], 8, axis=1)
        close(eight, pond.rollout(z, expanded, update)[:, -1])
        if name == 'limit':
            close(one, eight)
        for duration in (*SECONDARY, 'pooled'):
            idx = np.ones(len(e), bool) if duration == 'pooled' else e[:, 2] == duration*60
            a, b = one[idx], eight[idx]
            _, m, u = physical(a, ten[idx], two[idx])
            _, n, v = physical(b, ten[idx], two[idx])
            print(duration, len(a)//2, name, fmt(order_change(a, b), m, n, u, v))


def short(z, e, methods):
    print('Short calls', len(z), 'branches. seconds method mean_heat max_heat mean_rime max_rime')
    for seconds in (0, .001, 1, 60):
        event = block(e, seconds)
        out = {name: update(z, event) for name, update in methods.items()}
        if not seconds:
            for q in out.values():
                np.testing.assert_array_equal(z, q)
        distances = {name: abs(q-z) for name, q in out.items()}
        distances['learned_vs_coarse'] = abs(out['learned']-out['coarse'])
        for label, d in distances.items():
            print(seconds, label, fmt(d[:, 0].mean(), d[:, 0].max(), d[:, 1].mean(), d[:, 1].max()))


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    start, weather = pond.generate('train')
    methods = {'limit': solver(0), 'coarse': solver(3600), 'learned': pond.fit(start, weather)}
    z = pond.rollout(start, weather[:, :3], solver(10))[:, -1]
    e = weather[:, 3]
    assert z.shape == (1024, 2)
    np.testing.assert_array_equal(e[::2], e[1::2])
    ten, two = references(z, e)
    for task, times in ((observe, PRIMARY), (on_grid, SECONDARY)):
        chosen = np.isin(e[:, 2], np.array(times)*60)
        np.testing.assert_array_equal(chosen[::2], chosen[1::2])
        task(z[chosen], e[chosen], ten[chosen], two[chosen], methods)
    short(z, e, methods)
    print('PASS matched starts, preview identity, aligned durations and 28 scalar endpoints')


if __name__ == '__main__':
    main()
