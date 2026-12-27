"""Audit all intermediate assignments by independent interpolation and integration."""
from fractions import Fraction as F
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
from test_fields import exact
import zero_cov as z


def law(a,b,w,grid):
    n = 256
    if not 0<=w<=1:
        raise ValueError('weight')
    rows,cols = [F(0)]*n,[F(0)]*n
    expected = F(0)
    bounds = [F(0),F(0)]
    edge = [F(i,128)-1 for i in range(257)]
    integrals = [(v*v-u*u)/2 for u,v in zip(edge,edge[1:])]
    for perm,mass in ((a,w),(b,1-w)):
        for i,j in enumerate(perm):
            rows[i] += mass/n
            cols[j] += mass/n
            expected += mass/n*128**2*integrals[i]*integrals[j]
            for k,g in enumerate(grid):
                bounds[k] += mass/n*g[i][j]
    if set(rows+cols)!={F(1,n)} or expected:
        raise ValueError('marginals or moment')
    return tuple(bounds)


def audit(fields,key,result,band):
    low,high = exact(fields,128,-1)
    target = 0 if key=='low' else 123
    def check(p):
        assert sorted(p)==list(range(256))
        for g in (low,high):
            assert sum(g[i][j] for i,j in enumerate(p))==target
    start = z.starts()[key]
    assert z.mix(start,low,high,check)==result
    swaps,kind,a,b,w = result
    assert kind=='bracket' and swaps==dict(low=41,high=17)[key]
    assert law(a,b,w,(low,high))==band==(F(target,256),)*2
    for u,v,t in [(start,start,F(1)),(a,b,1-w),(a,a,F(1)),(a,b,F(1,2))]:
        try:
            law(u,v,t,(low,high))
        except ValueError:
            continue
        raise AssertionError('correlated control accepted')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    out = StringIO()
    with redirect_stdout(out):
        z.report(audit)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('ZeroCov.md').read_text()
