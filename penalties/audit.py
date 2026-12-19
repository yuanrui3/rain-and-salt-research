"""Recompute the acceptance decision from released rows and check earlier controls."""
from pathlib import Path
import numpy as np
from objective import WEIGHTS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOL = 1.01e-9


def check():
    data = [line.split() for line in (HERE/'weather.txt').read_text().splitlines()]
    def get(*keys):
        rows = [r[len(keys):] for r in data if r[:len(keys)] == list(keys)]
        assert len(rows) == 1
        return rows[0]
    def values(*keys):
        return np.asarray(get(*keys), float)
    def same(a, b):
        np.testing.assert_allclose(a, b, rtol=0, atol=TOL)

    # Verify that every earlier matched coarse and continuous metric agrees.
    old = (ROOT/'observations/results.txt').read_text().splitlines()
    for line in old:
        r = line.split()
        if r[0] in ('coarse', 'limit') and r[1] == 'commit':
            if r[2] in ('early', 'late'):
                same(values('errors', r[0], r[2])[[2, 3, 8, 5, 7]], np.asarray(r[3:], float))
            else:
                same([values('modes', r[0], k)[4] for k in ('ice','rough','normal')],
                     np.asarray(r[3:6], float))
                same(values('counts', r[0])[-2:], np.asarray(r[-2:], float))

    drift, scores, counts = {}, {}, {}
    for arm in (*WEIGHTS, 'coarse', 'step60', 'limit'):
        scores[arm] = np.stack([values('errors', arm, t) for t in ('early', 'late')])
        same(scores[arm].mean(0), values('errors', arm, 'average'))
        modes = np.stack([values('modes', arm, k) for k in ('ice','rough','normal')])
        drift[arm] = modes[:, -1]
        same(drift[arm], 4*modes[:, 3])
        counts[arm] = values('counts', arm)[:4].reshape(2, 2)

    columns = get('errors','method','time')
    assert columns == 'heat rime ice ice_order rough rough_order normal normal_order order_2s near'.split()
    for control in ('main', 'scaled', 'coarse'):
        delta = scores['both'] - scores[control]
        avg = delta.mean(0)
        change = drift['both'] - drift[control]
        row = get('both_minus', control)
        same(avg, np.array(row[:10], float))
        same(change, np.array(row[11:], float))
        # Classify from the individual printed schedules, without running the scorer.
        failed = {columns[j] for j in (3, 5, 7, 8) if avg[j] >= -1e-9}
        if change[0] >= -1e-9:
            failed.add('ice_drift')
        for k, v in zip(('rough_drift','normal_drift'), change[1:]):
            if v > 1e-9:
                failed.add(k)
        for i, t in enumerate(('early','late')):
            for j in (0, 1, 2, 4, 6):
                if delta[i,j] > 1e-9:
                    failed.add(t+'_'+columns[j])
            for j, name in enumerate(('false','missed')):
                if counts['both'][i,j] > counts[control][i,j]:
                    failed.add(t+'_'+name)
        assert failed == set(get('failed_against', control))
        print(control, len(failed), 'failed conditions')
    assert get('interaction','rule') == ['fail','coarse','rule','fail']
    print('PASS previous controls, nine means, 27 drifts, paired differences and decision lists')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
