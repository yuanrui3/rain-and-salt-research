"""Cross-fit a single terminal correction on the original training pairs only."""
from pathlib import Path
import sys
import numpy as np

from objective import BASIS, WEIGHTS, transform
from verify import audit_fit, close

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from observations import study as obs

TIE = 1e-9
SCHEDULE = ('early', 'late')
SURFACE = obs.surface


def paired(x):
    return x.reshape(-1, 2, *x.shape[1:])


def inputs():
    initial, events = obs.pond.generate('train')
    selected = np.isin(events[:, 3, 2], np.array(obs.PRIMARY)*60)
    np.testing.assert_array_equal(selected[::2], selected[1::2])
    events = events[selected]
    z = obs.pond.rollout(initial[selected], events[:, :3], obs.solver(10))[:, -1]
    e = events[:, 3]
    np.testing.assert_array_equal(e[::2], e[1::2])
    cold = events[::2, 1, 3] < 0
    seconds = e[::2, 2]
    assert len(z) == 328
    ref, fine = [obs.solver(dt)(z, e) for dt in (10, 2)]
    folds = np.full(len(cold), -1)
    checked = 0
    for minutes in obs.PRIMARY:
        match = seconds == minutes*60
        for flag in (False, True):
            ids = np.flatnonzero(match & (cold == flag))
            assert len(ids) >= 4
            folds[ids] = np.arange(len(ids)) % 4
        for pair in np.flatnonzero(match)[[0, -1]]:
            for row in (2*pair, 2*pair+1):
                scalar = obs.propagate(z[row], np.delete(e[row], 1), e[row, 1])
                np.testing.assert_allclose(fine[row], scalar, atol=1e-10, rtol=0)
                checked += 1
    assert checked == 20 and np.all(folds >= 0)
    print('pairs', len(cold), 'folds', *np.bincount(folds), 'scalar endpoints', checked)
    controls, design = {}, []
    for label, dt in [('coarse', 3600), ('step60', 60), ('limit', 0)]:
        update = obs.solver(dt)
        schedules = []
        for t in (np.full_like(e[:, 2], 480.), e[:, 2]-480):
            mid, end = obs.policy(update, z, e, t, True)
            schedules.append(paired(end))
            if label == 'coarse':
                remaining = obs.block(e, e[:, 2]-t)
                design.append(paired(np.column_stack((mid, remaining, end))))
        if label != 'coarse':
            for q in schedules:
                close(q, paired(update(z, e)))
        controls[label] = np.concatenate(schedules, axis=1)
    x = np.concatenate(design, axis=1)
    assert x.shape == (164, 4, 15)
    np.testing.assert_array_equal(x[..., -2:], controls['coarse'])
    return x, folds, paired(ref), paired(fine), controls


def features(x, fitting):
    rows = x[fitting].reshape(-1, 15)
    z = (x-rows.mean(0))/np.maximum(rows.std(0), 1e-10)
    rng = np.random.default_rng(18023)
    w = rng.normal(0, 1/np.sqrt(15), size=(15, 96))
    b = rng.normal(0, .3, 96)
    return np.concatenate([z, np.ones_like(z[..., :1]), np.tanh(z@w + b)], axis=-1)


def crossfit(x, folds, ref):
    coarse = x[..., -2:]
    targets = np.tile(ref, (1, 2, 1))-coarse
    out = {arm: np.full_like(coarse, np.nan) for arm in WEIGHTS}
    visits = {arm: np.zeros(coarse.shape[:2], int) for arm in WEIGHTS}
    for f in range(4):
        valid = folds == f
        train = ~valid
        phi = features(x, train)
        # Verify that excluded rows cannot affect training standardization.
        close(phi[train], features(x[train], slice(None)))
        for arm in WEIGHTS:
            coef, alt = audit_fit(phi[train], targets[train], arm)
            assert coef.shape == (112, 2)
            error = phi[train]@coef-targets[train]
            def costs(e):
                return np.sum(transform(e, arm).reshape(len(e), 4, 2)**2, axis=(1, 2))
            for swap in ([1, 0, 3, 2], [2, 3, 0, 1]):
                close(costs(error), costs(error[:, swap]))
            delta = phi[valid]@coef
            np.testing.assert_allclose(delta, phi[valid]@alt, atol=1e-9, rtol=0)
            q = coarse[valid]+delta
            q[..., 1] = np.where(q[..., 0] < 0, np.clip(q[..., 1], 0, 1), 0)
            out[arm][valid] = q
            visits[arm][valid] += 1
    for arm, q in out.items():
        assert np.isfinite(q).all() and (visits[arm] == 1).all()
    print('PASS 24 fits, independent solves, paired relabeling and fold isolation')
    return out


def norm(a):
    return np.linalg.norm(a, axis=-1)


def decomposition(residual):
    # [pairs, four cells, sites, channels]. Each vector has unit sample weight.
    b, h, s, i = np.einsum('ac,pcuv->apuv', BASIS/2, residual)
    def ms(a):
        return np.mean(np.sum(a*a, axis=-1))
    vals = np.array([ms(v) for v in (b, h, s, i)])
    b2, h2, s2, i2 = vals
    e = residual.reshape(len(residual), 2, 2, *residual.shape[2:])
    contrast = e[:, :, 0]-e[:, :, 1]
    drift = ms(contrast[:, 1]-contrast[:, 0])
    close(ms(residual), vals.sum())
    close(ms(contrast), 4*(h2+i2))
    close(ms(e[:, 1]-e[:, 0]), 4*(s2+i2))
    close(drift, 16*i2)
    return np.sqrt(vals), np.sqrt(drift)


def material(frost, gate, mode):
    q = SURFACE.material(frost/255., gate, mode)
    close(norm(q[..., :3]), 1.)
    assert np.all(q[gate == 0] == [0, 0, 1, .09])
    return q


def show(values):
    return ' '.join(f'{v:.11f}' for v in values)


def score(name, q, ref, fine, gate, target, quiet):
    ice = SURFACE.mm(q)
    mm = SURFACE.mm(ref)
    frost = SURFACE.packed(q)[..., 2]
    changed = frost[:, :2] != frost[:, 2:]
    m = material(frost, np.tile(gate, (1, 2)), 'neural')
    repeated = np.tile(ref, (1, 2, 1))
    errors = {k: abs(q[..., j]-repeated[..., j]).reshape(-1, 2, 2).mean(2)
              for j, k in enumerate(('heat', 'rime'))}
    drift = {}
    for k, pred, actual in [('ice', ice[..., None, None], mm[..., None, None]),
                            ('rough', m[..., 3:], target[..., 3:]),
                            ('normal', m[..., :3], target[..., :3])]:
        residual = pred-np.tile(actual, (1, 2, 1, 1))
        modes, drift[k] = decomposition(residual)
        print('modes', name, k, show([*modes, drift[k]]))
        e = residual.reshape(len(q), 2, 2, *actual.shape[2:])
        errors[k] = norm(e).mean(axis=(2, 3))
        errors[k+'_order'] = norm(e[:, :, 0]-e[:, :, 1]).mean(2)
    a = ice.reshape(-1, 2, 2)
    b = mm[:, None, :]
    u = SURFACE.mm(fine)
    errors['order_2s'] = abs((a[:, :, 0]-a[:, :, 1])-(u[:, 0]-u[:, 1])[:, None])
    errors['near'] = errors['ice_order'][quiet]
    counts = np.stack([((a > .2) & (b == 0)).sum(axis=(0, 2)),
                       ((a == 0) & (b > .2)).sum(axis=(0, 2))], axis=1)
    assert tuple(errors) == COLUMNS
    means = np.column_stack([v.mean(0) for v in errors.values()])
    for label, values in zip((*SCHEDULE, 'average'), (*means, means.mean(0))):
        print('errors', name, label, show(values))
    print('counts', name, *counts.ravel(), changed.sum(), (changed & (gate == 0)).sum())
    return errors, drift, counts


COLUMNS = ('heat', 'rime', 'ice', 'ice_order', 'rough', 'rough_order',
           'normal', 'normal_order', 'order_2s', 'near')


def compare(scores, control):
    a, da, ca = scores['both']
    b, db, cb = scores[control]
    diff = {k: (a[k]-b[k]).mean(0) for k in a}
    d = {k: da[k]-db[k] for k in da}
    print('both_minus', control, show([v.mean() for v in diff.values()]),
          'drift', show(d.values()))
    failures = []
    if d['ice'] >= -TIE:
        failures.append('ice_drift')
    for k in ('ice_order', 'order_2s', 'rough_order', 'normal_order'):
        if diff[k].mean() >= -TIE:
            failures.append(k)
    for k in ('rough', 'normal'):
        if d[k] > TIE:
            failures.append(k+'_drift')
    for j, label in enumerate(SCHEDULE):
        for k in ('heat', 'rime', 'ice', 'rough', 'normal'):
            if diff[k][j] > TIE:
                failures.append(label+'_'+k)
        for idx, k in enumerate(('false', 'missed')):
            if ca[j, idx] > cb[j, idx]:
                failures.append(label+'_'+k)
    print('failed_against', control, *(failures or ['none']))
    return not failures


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    x, folds, ref, fine, predictions = inputs()
    predictions.update(crossfit(x, folds, ref))
    packed = SURFACE.packed(ref)
    gate = SURFACE.smooth((packed[..., 0]/255.-.04)/.90)
    active = (gate > 0).sum(1)
    truth = material(packed[..., 2], gate, 'reference')
    mm = SURFACE.mm(ref)
    quiet = abs(mm[:, 0]-mm[:, 1]) <= .02
    assert quiet.any()
    print('both one clear near', *(int((active == j).sum()) for j in (2, 1, 0)), quiet.sum())
    print('modes method channel B H S I drift')
    print('errors method time', *COLUMNS)
    print('counts method early_false early_missed late_false late_missed changed closed')
    scores = {k: score(k, q, ref, fine, gate, truth, quiet) for k, q in predictions.items()}
    print('both_minus control', *COLUMNS, 'drift ice rough normal')
    checks = [compare(scores, control) for control in ('main', 'scaled', 'coarse')]
    print('interaction rule', 'pass' if all(checks[:2]) else 'fail',
          'coarse rule', 'pass' if checks[2] else 'fail')


if __name__ == '__main__':
    main()
