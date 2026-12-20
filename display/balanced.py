"""Balanced two-frame lighting on existing synthetic windshield forecasts."""
from functools import lru_cache
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'sensitivity'))
import transfer as t

GRID = np.arange(-1, 34)/64
EPS = 1e-10


def choices(n):
    rows = np.arange(n)
    paths = np.array([p for p in permutations(range(n))
                      if all(i != j for i, j in enumerate(p))], dtype=int)
    assert paths.shape == ({4: 9, 8: 14833}[n], n)
    inverse = np.argsort(paths, axis=1)
    assert np.all(np.take_along_axis(paths, inverse, axis=1) == rows)
    assert set(map(tuple, paths)) == set(map(tuple, inverse))
    return paths


def edge(a, b):
    """MAE at each weight. Only opposite signs can cancel inside [0,1]."""
    x, y = abs(a), abs(b)
    ans = (1-GRID)*x.mean() + GRID*y.mean()
    # Subtract twice the smaller weighted magnitude on opposite-sign rows.
    opposite = ((a < 0) & (b > 0)) | ((a > 0) & (b < 0))
    if opposite.any():
        u, v = x[opposite], y[opposite]
        # First grid index where (1-w)*u <= w*v. Ties give equal terms.
        k = np.ceil(64*u/(u+v)).astype(int)
        left = np.bincount(k, weights=u, minlength=65).cumsum()[:34]
        right = np.bincount(k, weights=v, minlength=65)[::-1].cumsum()[::-1][1:35]
        w = GRID[1:]
        ans[1:] -= 2*((1-w)*left+w*right)/a.size
    ans[0] = np.mean(abs(a+GRID[0]*(b-a)))
    return ans


def direct(e, path, w):
    return t.mae((1-w)*e+w*e[..., path])


def matrices(e):
    n = e.shape[-1]
    out = np.empty((35, n, n))
    rows = np.ascontiguousarray(e.reshape(-1,n).T)
    for i, a in enumerate(rows):
        for j, b in enumerate(rows):
            out[:,i,j] = edge(a,b)
            for k in (0,16,32):
                t.check(out[k+1,i,j], np.mean(abs((1-k/64)*a+(k/64)*b)))
        t.check(out[:,i,i], np.mean(abs(a)))
        t.check(edge(a, np.zeros_like(a)), (1-GRID)*np.mean(abs(a)))
    assert np.isfinite(out).all()
    t.check(out[33], out[33].T)
    t.check(out[32], out[34].T)
    return out


def extrema(cost):
    """Independent subset assignment recursion, excluding self-edges."""
    n = len(cost)
    @lru_cache(None)
    def endpoints(i, available):
        if i == n:
            return 0., 0.
        low, high = np.inf, -np.inf
        for j in range(n):
            bit = 1 << j
            if i != j and available & bit:
                a, b = endpoints(i+1, available ^ bit)
                low = min(low, a+cost[i,j])
                high = max(high, b+cost[i,j])
        return low, high
    return np.asarray(endpoints(0, (1 << n)-1))/n


def curves(edges, paths):
    n = paths.shape[1]
    loss = sum(edges[:,i,paths[:,i]] for i in range(n))/n
    dd = np.diff(loss, n=2, axis=0)
    assert np.min(dd) >= -1e-12
    dd = np.maximum(dd, 0.)
    return loss[1:-1], np.maximum(dd[:-1], dd[1:])/2


def summarize(first, second, paths):
    a, x = curves(first, paths)
    b, y = curves(second, paths)
    gap = a-b
    for k in (0,16,32):
        t.check([gap[k].min(),gap[k].max()], extrema(first[k+1]-second[k+1]))
    raw = gap[0,0]
    t.check(gap[0], raw)
    lo = (np.minimum(gap[:-1],gap[1:])-x).min()
    hi = (np.maximum(gap[:-1],gap[1:])+y).max()
    assert lo <= gap.min() <= raw <= gap.max() <= hi
    metrics = (raw, gap.min(), gap.max(), lo, hi)
    if abs(raw) <= EPS:
        return metrics, 'raw_tie', None
    flips = np.flatnonzero(np.sign(raw)*gap < -EPS)
    if flips.size:
        k, i = divmod(int(flips[0]), len(paths))
        return metrics, 'reversed', (k, paths[i], gap[k,i])
    stable = hi < -EPS if raw < 0 else lo > EPS
    return metrics, 'robust' if stable else 'unresolved', None


def verify_sequence(image, target, residual):
    """Blend frames before differencing the four branches."""
    n = image.shape[-1]
    cycle = np.roll(np.arange(n), -1)
    def raw(y):
        blended = (3*y + y[...,cycle])/4
        return (blended[:,0,1]+blended[:,1,0])-(blended[:,1,1]+blended[:,0,0])
    field = raw(image)-raw(target)
    t.check(field, .75*residual+.25*residual[...,cycle])
    t.check(t.mae(field), direct(residual, np.argsort(cycle), .75))


def compare(step, group, family, key, a, b, data, paths):
    e, first = data[a]
    f, second = data[b]
    values, outcome, witness = summarize(first, second, paths)
    t.check(values[0], t.mae(e)-t.mae(f))
    details = ['-', '-', '-']
    if witness is not None:
        k, path, g = witness
        actual = direct(e,path,k/64)-direct(f,path,k/64)
        t.check(actual, g)
        assert actual*np.sign(values[0]) < -EPS
        details = [k, ','.join(map(str,path)), f'{actual:.13f}']
    return ' '.join(map(str,[step,group,family,key,*(f'{v:.13f}' for v in values),
                             outcome,*details]))


def run():
    prior = {}
    for row in (ROOT/'sensitivity'/'transfer.txt').read_text().splitlines():
        fields = row.split()
        if fields[0] == 'cell' and fields[1] != 'step':
            prior[tuple(fields[1:5])] = float(fields[6])
    assert len(prior) == 36
    paths = {n:choices(n) for n in (4,8)}
    states = t.base.inputs()
    table = t.base.trial.fit(*t.base.trial.training())
    lines = []
    for step in (2,10):
        y = states[step]
        estimates = dict(t.forecast(step,y), Replay=y)
        target = t.shade(t.study.material(y,'reference'))[0]
        truth = t.checked_contrast(target)
        assert target.shape == (512,2,2,64,12)
        groups = {name:{} for name in t.GROUPS}
        for arm in t.ARMS:
            z = estimates[arm]
            materials = {'analytic':t.study.material(z,'reference'),
                         'table':t.base.trial.table_surface(z,t.study.IDS,table),
                         'neural':t.study.material(z,'neural')}
            for mode, surface in materials.items():
                image = t.shade(surface)[0]
                residual = t.checked_contrast(image)-truth
                for group, sl in t.GROUPS.items():
                    e = residual[...,sl]
                    t.check(t.mae(e), prior.pop((str(step),group,arm,mode)))
                    verify_sequence(image[...,sl], target[...,sl], e)
                    costs = matrices(e)
                    if arm=='Replay' and mode=='analytic':
                        assert not np.any(e) and not np.any(costs)
                    groups[group][arm,mode] = e, costs
        for group, data in groups.items():
            p = paths[data['Replay','table'][0].shape[-1]]
            for mode in t.MODES:
                lines.append(compare(step,group,'forecast',mode,('Combined',mode),
                                     ('WeatherFlag',mode),data,p))
            for arm in t.ARMS:
                lines.append(compare(step,group,'material',arm,(arm,'table'),
                                     (arm,'neural'),data,p))
    assert not prior and len(lines)==24
    print('step group family fixed raw minimum maximum lower upper decision k predecessor gap')
    print(*lines,sep='\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
