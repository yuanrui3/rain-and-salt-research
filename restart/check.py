"""Constructed save/reload and eviction controls. No measured collision data."""
import json
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'contact'), str(ROOT / 'footprint')]
import reference as ref
import replay as f

SURFACE = sha256(json.dumps([100, f.XY.tolist()]).encode()).hexdigest()
TIMES = (10, 12, 14, 16)
SAVES = (2, 3, 7, 8, 10, 12, 14, 16)
POLICIES = ('ordinary', 'pressure', 'lost')
assert f.XY.tolist() == [list(p) for p in ref.POINTS]


def start():
    return 0, np.where(f.Y >= 0, .25, 0.), False


def advance(state, end, parts, action, policy):
    t, film, record = state
    assert end >= t and parts in (1, 2, 4, 8) and policy in POLICIES
    z = film.copy()
    expiry = 16 if policy == 'ordinary' else 10
    for i in range(parts):
        left = t + (end-t)*i/parts
        right = t + (end-t)*(i+1)/parts
        cuts = sorted({e for e in (3, 7, expiry, 14) if left < e <= right} | {right})
        for cut in cuts:
            if cut == left:
                continue
            z = np.maximum(z - max(0., cut-max(8., left))/16, 0.)
            if cut == 3 and action:
                z[(f.X/6)**2 + (f.Y/4)**2 <= 1] += .5
                record = True
            if cut == 7:
                z[f.X <= 0] *= .5
            if cut == expiry:
                if record and policy == 'lost':
                    # Deliberately rebuild from a history missing the deposit.
                    z, _ = f.replay(False, False, expiry, 1)
                record = False
            if cut == 14:
                z.fill(0.)
            left = cut
    return end, z, record


def save(state, action, policy):
    t, z, record = state
    return json.dumps([SURFACE, action, policy, t, z.tolist(), record], allow_nan=False)


def restore(payload, action, policy, time):
    surface, hit, mode, t, values, record = json.loads(payload)
    if (surface != SURFACE or hit is not action or mode != policy or
            type(t) is not int or t != time or type(record) is not bool):
        raise ValueError('incompatible restart')
    z = np.asarray(values, dtype=float)
    if z.shape != (len(f.XY),) or not np.isfinite(z).all() or (z < 0).any() or (z > 1).any():
        raise ValueError('invalid film')
    return t, z, record


def check(state, action, policy):
    t, z, record = state
    retained = action and 3 <= t < (16 if policy == 'ordinary' else 10)
    assert record is retained
    effective = action and not (policy == 'lost' and t >= 10)
    truth = [ref.thickness(x, y, t, effective) for x, y in ref.POINTS]
    np.testing.assert_array_equal(z, truth)
    return f.shade(z, z > 0)


def rejection_checks():
    s = advance(start(), 7, 1, True, 'ordinary')
    raw = json.loads(save(s, True, 'ordinary'))
    for field, wrong in enumerate(('different', False, 'pressure', 8, [], 1)):
        altered = raw.copy()
        altered[field] = wrong
        try:
            restore(json.dumps(altered), True, 'ordinary', 7)
        except ValueError:
            continue
        raise AssertionError('accepted incompatible checkpoint')


def run():
    rejection_checks()
    rows = {}
    count = 0
    for end in TIMES:
        for policy in POLICIES:
            pair = []
            for action in (False, True):
                direct = advance(start(), end, 1, action, policy)
                material = check(direct, action, policy)
                pair.append((direct[1], material, direct[2]))
                for t in SAVES:
                    if t > end:
                        continue
                    prior = advance(start(), t, 1, action, policy)
                    before = check(prior, action, policy)
                    resumed = restore(save(prior, action, policy), action, policy, t)
                    np.testing.assert_array_equal(prior[1], resumed[1])
                    np.testing.assert_allclose(check(resumed, action, policy), before,
                                               rtol=0, atol=1e-12)
                    for parts in (1, 2, 4, 8):
                        result = advance(resumed, end, parts, action, policy)
                        assert result[0] == end and result[2] == direct[2]
                        np.testing.assert_array_equal(result[1], direct[1])
                        np.testing.assert_allclose(check(result, action, policy), material,
                                                   rtol=0, atol=1e-12)
                        count += 1
            (a, x, _), (b, y, record) = pair
            rows[end, policy] = (b-a, y-x, record, a > 0, b > 0)
    print('Restart comparisons', count, 'incompatible checkpoints rejected', 6)
    print('s policy record changed_ref shared_ref unequal_ref group n thickness_mm roughness normal')
    for end in TIMES:
        expected, target, _, mask0, mask1 = rows[end, 'ordinary']
        shared, edge = mask0 & mask1, mask0 ^ mask1
        for policy in POLICIES:
            delta, material, flag, _, _ = rows[end, policy]
            if policy != 'lost':
                np.testing.assert_array_equal(delta, expected)
                np.testing.assert_allclose(material, target, atol=1e-12, rtol=0)
            else:
                assert flag == rows[end, 'pressure'][2]
                assert not delta.any() and not material.any()
                if end < 14:
                    assert expected.any() and target[:, 3].any() and target[:, :3].any()
            errors = np.column_stack((abs(delta-expected), abs(material[:, 3]-target[:, 3]),
                                      np.linalg.norm(material[:, :3]-target[:, :3], axis=1)))
            for group, use in (('all', np.ones_like(edge)), ('unequal', edge)):
                scores = (' '.join(f'{v:.9f}' for v in errors[use].mean(axis=0))
                          if use.any() else 'NA NA NA')
                print(end, policy, int(flag), np.count_nonzero(expected), shared.sum(),
                      edge.sum(), group, use.sum(), scores)


if __name__ == '__main__':
    run()
