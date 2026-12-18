"""Training and development only. No target test groups are generated here."""
from cell import advance
import numpy as np


def generate(partition):
    pairs, seed = {'train': (512, 18021), 'dev': (128, 18022)}[partition]
    rng = np.random.default_rng(seed)
    def u(lo, hi):
        return rng.uniform(lo, hi, pairs)
    h = u(-3., 3.)
    r = np.where(h < 0., u(0., 1.), 0.)
    z = np.repeat(np.column_stack([h, r]), 2, axis=0)
    offshore, fetch = u(0., .8), u(0., 1.)
    wetcold = np.arange(pairs) % 2 == 0
    def segment(temp, rain, sun, minutes=None):
        secs = rng.integers(1, 19, pairs) * 480. if minutes is None else np.full(pairs, minutes*60.)
        return np.column_stack([offshore, fetch, secs, temp, u(1., 8.), sun, u(0., 1.),
                                u(0., 16.), rain, u(50., 100.), u(0., .2)])
    start = segment(u(-5., 2.), u(0., .2), u(-.6, .2))
    wet = segment(np.where(wetcold, u(-9., -2.), u(.5, 6.)), u(.4, 4.), u(-.6, .2))
    dry = segment(np.where(wetcold, u(.5, 6.), u(-9., -2.)), np.zeros(pairs), u(-.6, .2))
    common = segment(u(-3., 2.), np.zeros(pairs), u(-.6, .15))
    thaw = segment(u(7., 12.), u(.5, 3.), u(.4, .8), minutes=184)
    events = np.stack([np.stack([start, wet, dry, common, thaw], 1),
                       np.stack([start, dry, wet, common, thaw], 1)], 1).reshape(2*pairs, 5, 11)
    np.testing.assert_array_equal(events[::2], events[1::2][:, [0, 2, 1, 3, 4]])
    assert np.all(events[::2, 1, 8] > 0.) and np.all(events[::2, 2, 8] == 0.)
    return z, events


def rollout(z, events, method, subdivisions=1):
    history = [z]
    for e in events.transpose(1, 0, 2):
        block = e.copy()
        block[:, 2] /= subdivisions
        for _ in range(subdivisions):
            z = method(z, block)
            assert np.isfinite(z).all() and ((z[:, 1] >= 0) & (z[:, 1] <= 1)).all()
            assert (z[z[:, 0] >= 0, 1] == 0).all()
        history.append(z)
    return np.stack(history, axis=1)


def fit(z, events):
    states = rollout(z, events, lambda a,b: advance(a,b,10))
    src, target = states[:, :-1].reshape(-1,2), states[:, 1:].reshape(-1,2)
    e = events.reshape(-1, 11)
    coarse = advance(src, e, 3600)
    x = np.column_stack([src, e, coarse])
    center, scale = x.mean(0), np.maximum(x.std(0), 1e-10)
    rng = np.random.default_rng(18023)
    w = rng.normal(0., 1/np.sqrt(x.shape[1]), (x.shape[1], 96))
    bias = rng.normal(0., .3, 96)
    def features(x):
        f = (x-center)/scale
        return np.column_stack([f, np.ones(len(f)), np.tanh(f@w+bias)])
    phi = features(x)
    coef = np.linalg.solve(phi.T@phi + .05*np.eye(phi.shape[1]), phi.T@(target-coarse))
    def learned(q, event):
        baseline = advance(q, event, 3600)
        correction = features(np.column_stack([q,event,baseline])) @ coef
        state = baseline + correction
        state[:, 1] = np.where(state[:, 0] >= 0., 0., np.clip(state[:, 1], 0., 1.))
        state[event[:, 2] == 0] = q[event[:, 2] == 0]
        return state
    return learned


def thickness(state):
    return np.maximum(-state[:, 0], 0.)


def gap(ice):
    return ice[::2] - ice[1::2]


def score(q, ref):
    y, actual = thickness(q), thickness(ref)
    errors = abs(q-ref).reshape(-1,2,2).mean(1)
    per_pair = np.column_stack([errors, abs(gap(y)-gap(actual))])
    assert np.isfinite(per_pair).all()
    stale = ((y > .2) & (actual == 0)).sum()
    missed = ((y == 0) & (actual > .2)).sum()
    return per_pair, stale, missed


def main():
    model = fit(*generate('train'))
    z, events = generate('dev')
    empty = events[:, 0].copy()
    empty[:, 2] = 0
    methods = {'coarse': lambda q,e: advance(q,e,3600),
               'step60': lambda q,e: advance(q,e,60),
               'limit': lambda q,e: advance(q,e,0), 'learned': model}
    truth = rollout(z, events, lambda q,e: advance(q,e,10))
    print('Training 512 nights, development 128 paired nights. Reference 10 s native replay.')
    trajectories = {}
    for name, method in methods.items():
        np.testing.assert_array_equal(method(z, empty), z)
        trajectories[name] = rollout(z, events, method)
    # Check the continuous derivation independently with a further replay.
    refined = rollout(z, events, lambda q,e: advance(q,e,2))
    for name, traj in [('10s', truth), ('2s', refined)]:
        err = abs(traj[:,1:] - trajectories['limit'][:,1:])
        print(f'{name} vs limit mean across endpoints heat/rime:', err.mean((0,1)))
    for j, label in [(4, 'common'), (5, 'washout')]:
        ref = truth[:, j]
        g = gap(thickness(ref))
        print(f'\n{label}: liquid {(ref[:,0]>=0).sum()}/256, ice >.2 {(ref[:,0]<-.2).sum()}/256, '
              f'gaps positive >.2 {(g>.2).sum()}, negative <−.2 {(g<-.2).sum()}, quiet {(abs(g)<=.02).sum()}')
        print('method      heat MAE  rime MAE  thickness gap MAE  false ice   missed')
        paired = {}
        for name, path in trajectories.items():
            e, stale, missed = score(path[:, j], ref)
            paired[name] = e
            print(f'{name:10} {e[:,0].mean():.7f} {e[:,1].mean():.7f} {e[:,2].mean():.7f} {stale:13} {missed:9}')
        if j == 4:
            d = paired['learned'] - paired['coarse']
            idx = np.random.default_rng(18025).integers(0, len(d), (5000,len(d)))
            print('Learned minus coarse, mean and 95% paired interval')
            for k, metric in enumerate(['heat','rime','gap']):
                a,b = np.quantile(d[idx,k].mean(1), [.025,.975])
                print(f'{metric:7} {d[:,k].mean():+.7f} [{a:+.7f}, {b:+.7f}]')
    print('\nMax absolute heat and rime drift across endpoints on subdivision:')
    for n in (2,4,8):
        for name, method in methods.items():
            path = rollout(z, events, method, n)
            drift = abs(path-trajectories[name]).max((0,1))
            print(f'{n:2} {name:9} {drift[0]:.6g} {drift[1]:.6g}')
            if name in ('limit','step60'):
                assert drift.max() < 1e-10
    print('PASS paired forcing, zero duration, state bounds, release, fixed 60 s and limit subdivision.')

if __name__ == '__main__':
    main()
