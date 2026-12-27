"""All 16 surface assignments on every original training night."""
import math
from pathlib import Path
import sys
import numpy as np
from full_cross import summarize, sign
from test_full_cross import check

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'sensitivity'))
import transfer as t

trial = t.base.trial
ROOT = Path(t.__file__).resolve().parents[1]


def verify_design():
    np.testing.assert_array_equal(t.study.IDS % 4, np.arange(512) % 4)
    grids = trial.pairs.coordinates()
    jitter = np.random.default_rng(8261).random((4,64,2))
    for g,uv in enumerate(grids):
        cells = np.array([divmod(j,8) for j in range(64)])
        np.testing.assert_array_equal(uv, (cells+jitter[g])/8)
        for p in range(4):
            f = np.arange(64)/64
            x = trial._features(uv,f,100+p)
            phases = np.random.default_rng(100+p).random(4)
            for j,(u,v) in enumerate(uv):
                angles = [math.tau*(a*u+b*v+h) for (a,b),h in zip(
                    [(3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)],phases)]
                direct = [op(z) for op in (math.sin,math.cos) for z in angles]
                t.check(x[j],direct+[2*f[j]-1])
    return grids


def contrast(z,uv,p,mode,table,original):
    xy = np.tile(uv,(z.size,1))
    frost = np.repeat(z.ravel(),64)
    if mode=='table':
        values = trial.lookup(xy,frost,100+p,1.,table)
    else:
        values = trial.evaluate(xy,frost,100+p,1.,None,mode)
    mat = values.reshape(512,2,2,64,4)
    if original is not None:
        t.check(mat[p::4],original[p::4])
    image = t.shade(mat)[0]
    out = t.checked_contrast(image)
    for i in (0,1,2,3,508,509,510,511):
        for j in (0,63):
            for lamp in range(12):
                a,b,c,d = image[i,:,:,j,lamp].ravel()
                assert abs(math.fsum([b,c,-a,-d])-out[i,j,lamp]) <= 1e-10
    return out


def scores():
    check()
    grids = verify_design()
    states = t.base.inputs()
    table = trial.fit(*trial.training())
    for step in (2,10):
        y = states[step]
        estimates = dict(t.forecast(step,y),Replay=y)
        data = {(step,group,arm):np.full((512,4,4),np.nan)
                for arm in t.ARMS for group in t.GROUPS}
        original = t.study.material(y,'reference')
        for p in range(4):
            for g,uv in enumerate(grids):
                ref = contrast(y,uv,p,'reference',table,original if p==g else None)
                for arm in t.ARMS:
                    z = estimates[arm]
                    network = t.study.material(z,'neural') if p==g else None
                    lookup = trial.table_surface(z,t.study.IDS,table) if p==g else None
                    n = contrast(z,uv,p,'neural',table,network)
                    l = contrast(z,uv,p,'table',table,lookup)
                    diff = abs(n-ref)-abs(l-ref)
                    for group,subset in t.GROUPS.items():
                        data[step,group,arm][:,p,g] = diff[...,subset].mean(axis=(1,2))
        yield from data.items()


def run():
    rows = (ROOT/'sensitivity/omit.txt').read_text().splitlines()
    assigned = {(int(r[1]),r[2],r[3]):float(r[4]) for r in map(str.split,rows)
                if r[0]=='cell' and r[1].isdigit()}
    assert len(assigned)==12
    results = {}
    for key,values in scores():
        m,c,span = summarize(values)
        assert abs(assigned.pop(key)-m[0]) <= 1.1e-10
        results[key] = m,c,span
    assert not assigned
    print('step light state A D P G F D-A F-D P-A G-A F-P-G+A lower tie higher min max assigned full uniform')
    for key,(m,c,(lo,hi)) in results.items():
        uniform = sign(lo) if sign(lo)==sign(hi) else 0
        print(*key,*(f'{v:.12f}' for v in m),*c,f'{lo:.12f}',f'{hi:.12f}',
              sign(m[0]),sign(m[4]),uniform)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
