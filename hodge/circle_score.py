"""Supply only permitted inputs to the bounds, then check the original maps."""
from math import fsum
from pathlib import Path
import numpy as np
from pole_score import branch,local,MODES,SCHEDULES
from circle_field import bounds,known,MARGIN

HERE = Path(__file__).resolve().parent
TOL = 1e-14
PRIMARY = ('analytic','Commit','Early',8)


def unit(x):
    if x.shape!=(2,221,3) or not np.isfinite(x).all() or np.any(x[:,:,2]<=0):
        raise ValueError('invalid upward field')
    return x/np.linalg.norm(x,axis=2,keepdims=True)


def permitted(source,raw,flags):
    # One scalar distance only at a single flag. The flagged side has a
    # known original normal. The unflagged error vector stays here.
    assert flags.shape==(2,221)
    for i,(left,right) in enumerate(flags.T):
        radius = None
        if left!=right:
            j = 1 if left else 0
            radius = float(np.linalg.norm(raw[j,i]-source[j,i]))
        yield tuple(raw[0,i]),tuple(raw[1,i]),bool(left),bool(right),radius


def decision(pooled,lengths,upper):
    results = [v < -MARGIN for v in (pooled,lengths,upper)]
    assert results==sorted(results)
    return ('none','circle','lengths','pooled')[sum(results)]


def measure(source,raw,after,flags,baseline):
    np.testing.assert_array_equal(flags,(source==[0.,0.,1.]).all(axis=2))
    source,raw,after = map(unit,(source,raw,after))
    rows = list(permitted(source,raw,flags))
    values,counts = bounds(rows)
    # The oracle correction is used only after the bounds are complete.
    change = local(source,after)[1]**2-local(source,raw)[1]**2
    marker = []
    for row,actual in zip(rows,change,strict=True):
        k,details = known(*row)
        if details is None:
            assert abs(actual-k)<=TOL
            marker.append('.')
            continue
        size,r,lo,hi,z = details
        assert lo-TOL<=actual<=hi+TOL
        assert hi<=2*size*r-size**2+TOL
        code = 'I' if hi < -MARGIN else 'H' if lo>MARGIN else 'U'
        if z>0:
            assert lo<=-size**2+TOL
        marker.append(code if z>0 else code.lower())
    k,e,r,p,l,low,high = values
    observed = fsum(change)/221
    assert low-TOL<=observed<=high+TOL and observed<=min(p,l)+TOL
    assert abs(baseline-observed)<=TOL
    return (*values,observed),counts,decision(p,l,high),''.join(marker)


def evaluate(label,maps,baseline):
    for mode in MODES:
        for name,times in SCHEDULES.items():
            seq = np.stack([maps[t] for t in times])
            records = [branch(seq[:,i],mode) for i in (0,1)]
            for j,t in enumerate(times):
                key = (label,mode,name,t)
                pair = [np.stack([s[k][j] for s in records]) for k in (2,3,4)]
                values,counts,status,sites = measure(seq[j],*pair,baseline[key])
                yield ' '.join([*map(str,key),*map(str,counts),
                                *(format(x,'.17g') for x in values),status,sites])
                if key==PRIMARY:
                    yield 'primary '+status


def main():
    from trace import inputs
    from pole_table import parse
    from pole_verify import verify
    lines = (HERE/'pole.txt').read_text().splitlines()
    cells,_ = parse(lines)
    baseline = {key:v[3]**2-v[2]**2 for key,v in cells.items()}
    tables = {m:{} for m in ('analytic','table','neural')}
    for t,m,v in inputs():
        if t in (2,3,7,8,14):
            assert t not in tables[m]
            tables[m][t] = v.copy()
    archive = iter(lines)
    for label,maps in tables.items():
        verify(label,maps,archive)
    assert next(archive,None) is None
    for label,maps in tables.items():
        for row in evaluate(label,maps,baseline):
            print(row)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
