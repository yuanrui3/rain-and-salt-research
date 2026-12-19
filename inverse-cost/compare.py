"""CPU cost screen using only previously inspected training storms."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'exposure'), str(ROOT / 'lookup')]
from study import GRIDS, SITES, base, invert, prefix, step
import trial

LABELS = ('thickness', 'order', 'net rough', 'net angle', 'table rough', 'table angle')
MARGINS = np.array([.001, .001, .00005, .005, .00005, .005])


def fit(start, blocks, observed):
    """No site identities, future states or post-skip forcing enter this fit."""
    n = len(start)
    fits = {'fixed': np.full(observed.shape[:2], .5)}
    for grid in GRIDS[1:]:
        _, bank = prefix(start, blocks, np.broadcast_to(grid, (n, len(grid))))
        for label, first in [('last',-1), ('history',0)]:
            col = invert(observed[:,:,first:], bank[:,:,first:], cuda=False)
            fits[f'{label} {len(grid)}'] = grid[col]
    return fits


def replay(start, blocks, post, site):
    z, _ = prefix(start, blocks, site)
    a,b,c = post
    return np.stack([step(step(step(z,u,site),v,site),c,site)
                     for u,v in [(a,b),(b,a)]],axis=2)


def table_surface(frost, gate, table):
    uv = np.tile(base.UV, (frost.size,1))
    f,g = [np.repeat(x.ravel(),len(base.UV)) for x in (frost,gate)]
    y = trial.lookup(uv, f, 100, g, table)
    np.testing.assert_array_equal(y[g==0],np.broadcast_to([0.,0.,1.,.09],y[g==0].shape))
    return y.reshape(*frost.shape,len(base.UV),4)


def measure(predicted, target, table):
    ref = base.mm(target)
    byte = base.packed(target).astype(float)/255
    gate = base.smooth((byte[...,0]-.04)/.90)
    surface = base.material(byte[...,2],gate,'reference')
    report = {}
    for method,z in predicted.items():
        x = base.mm(z)
        thickness = abs(x-ref).mean(axis=(1,2))
        effect = abs((x[:,:,0]-x[:,:,1])-(ref[:,:,0]-ref[:,:,1])).mean(axis=1)
        f = base.packed(z)[...,2].astype(float)/255
        values = [thickness, effect]
        for render in (base.material(f,gate,'neural'), table_surface(f,gate,table)):
            angle = np.linalg.norm(render[...,:3]-surface[...,:3],axis=-1)
            angle = np.degrees(2*np.arcsin(np.clip(angle/2,0,1)))
            rough = abs(render[...,3]-surface[...,3])
            values.extend([v.mean(axis=(1,2,3)) for v in (rough, angle)])
        report[method] = np.stack(values,axis=1)
        assert report[method].shape == (len(z),6)
        assert np.isfinite(report[method]).all()
    return report


def paired(a,b):
    delta = a-b
    draws = np.random.default_rng(8361).integers(0,len(a),(5000,len(a)))
    means = delta[draws].mean(1)
    lo,hi = np.quantile(means,[.025,.975],axis=0)
    return delta.mean(0), lo, hi


def check_public(scores, calm):
    path = ROOT / 'exposure' / ('case-01.md' if calm else 'case-00.md')
    seen = set()
    for line in path.read_text().splitlines():
        parts = [s.strip() for s in line.split('|')]
        if len(parts)==8 and parts[1] in scores:
            key=parts[1]
            np.testing.assert_allclose(scores[key].mean(0)[:4],np.asarray(parts[3:7],float),
                                       rtol=0,atol=5.001e-9)
            seen.add(key)
    assert seen == set(scores)


def screen(start, pre, post, sites, table, calm):
    assert all(not np.isin(grid,sites).any() for grid in GRIDS[1:])
    blocks=pre.copy()
    if calm:
        blocks[:,:,6]=0.
    truth = np.broadcast_to(sites,(len(start),len(sites)))
    _,observed=prefix(start,blocks,truth)
    estimates=fit(start,blocks,observed)
    if calm:
        for k in (128,4096):
            assert np.all(estimates[f'last {k}'] == .5 - .5/k)
            np.testing.assert_array_equal(estimates[f'last {k}'],estimates[f'history {k}'])
    estimates['known']=truth
    target=replay(start,blocks,post,truth)
    predicted={name:replay(start,blocks,post,site) for name,site in estimates.items()}
    scores=measure(predicted,target,table)
    assert (scores['known'][:,:2] == 0).all()
    if calm:
        for k in (128,4096):
            np.testing.assert_array_equal(scores[f'last {k}'],scores[f'history {k}'])
    return scores


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    start,pre,post = base.weather()
    assert len(start) == 96
    x,y = trial.training()
    table=trial.fit(x,y)
    trial.verify(x,y,table,base.MODEL)
    print('Training replay only. 96 storms, 16 sites per storm, 2 orders per site.')
    print('K   standalone steps   shared steps/site   bytes compared/site   material samples/site/renderer')
    for k in (128,4096):
        print(k,3*k+9,3*k//16+9,9*k,32)
    for calm in (True,False):
        scores=screen(start[:,:1],pre,post,SITES,table,calm)
        check_public(scores,calm)
        print('Calm' if calm else 'Wind')
        print('method           '+' '.join(f'{s:>12}' for s in LABELS))
        for name,vals in scores.items():
            print(f'{name:16} '+' '.join(f'{x:12.8f}' for x in vals.mean(0)))
        if not calm:
            avg,lo,hi = paired(scores['history 128'],scores['history 4096'])
            print('Paired differences, 128 minus 4096, 5000 storm draws')
            print('endpoint            mean          low         high       margin    within')
            for label,m,l,h,budget in zip(LABELS,avg,lo,hi,MARGINS):
                print(f'{label:12} {m:+.9f} {l:+.9f} {h:+.9f} {budget:.9f}    {h < budget}')
            print('All training margins met:', bool((hi<MARGINS).all()))
    print('PASS published means, exact calm ties, known exposure and zero support')


if __name__ == '__main__':
    main()
