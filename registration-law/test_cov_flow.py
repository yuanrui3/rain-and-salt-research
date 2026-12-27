"""Independent integral, row capacity and residual checks."""
from fractions import Fraction as F
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
from itertools import product
import numpy as np
import cov_flow as f
from test_fields import exact


def audit(fields,m,cols,trials,moments,weight,relaxed):
    n = 2*m
    lo,hi = exact(fields,m,-1)
    release = set()
    certain = possible = required = routed = 0
    for j in range(n):
        must = sum(row[j] for row in lo)
        may = sum(row[j] for row in hi)
        assert cols[j]==int(must>m)
        if cols[j]:
            certain += n-may
            possible += n-must
        else:
            certain += must
            possible += may
            required += may
            routed += min(may,m)
            candidates = [i for i in range(n) if lo[i][j]!=hi[i][j]]
            release.update((i,j) for i in candidates[:max(0,may-m)])
    assert required-routed==len(release)>0
    assert (required,routed,certain-len(release),possible)=={
        64:(620,614,2616,2849),128:(2252,2247,10737,11195)}[m]
    assert 0<weight<1
    mixed = F(0)
    for (mask,deficit,_),expected,w in zip(trials,moments,(weight,1-weight),strict=True):
        assert deficit==0
        assert np.all(abs(mask)==1)
        for axis in (0,1):
            assert not np.any(mask.sum(axis=axis))
        num = 0
        # Each entry charges the smallest signed contribution over admissible outcomes.
        worst = error = 0
        for i,j in product(range(n),repeat=2):
            s = int(mask[i,j])
            num += s*(2*i+1-n)*(2*j+1-n)
            a,b = lo[i][j]-int(cols[j]),hi[i][j]-int(cols[j])
            want = 0 if (i,j) in release else (1 if b>0 else -1 if a<0 else 0)
            assert relaxed[i,j]==want and (not want or want==s)
            worst += min(s*a,s*b)
            error += max(abs(a)-s*a,abs(b)-s*b)
        assert worst>=certain-len(release) and error<=2*len(release)
        assert num==expected
        mixed += w*F(num,n**4)
    assert mixed==0


def impossible():
    # Three rows each require two selections, all from the same two columns.
    grid = np.zeros((4,4),dtype=int)
    grid[:3,2:] = -1
    for order in (False,True):
        signs,deficit,cut = f.solve(grid,order)
        assert deficit==2 and 8 in cut and 9 not in cut
        capacity = sum(2 for i in range(4) if i not in cut)
        capacity += sum(2 for j in range(4) if 4+j in cut)
        capacity += sum(1 for i,j in product(range(4),repeat=2)
                        if i in cut and 4+j not in cut and grid[i,j]==0)
        assert capacity==6==int((signs==1).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    impossible()
    buf = StringIO()
    with redirect_stdout(buf):
        f.report(audit)
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('CovFlow.md').read_text()
