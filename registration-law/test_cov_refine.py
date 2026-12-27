"""Sweep uncertain cells by level with independent integer tent interpolation."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
from functools import lru_cache
import cov_refine as r


def sweep(fields,n,frontier):
    @lru_cache(None)
    def node(i,j):
        tx = [(k,n-abs(i-n-n*k)) for k in (-1,0,1) if abs(i-n-n*k)<n]
        ty = [(k,n-abs(j-n-n*k)) for k in (-1,0,1) if abs(j-n-n*k)<n]
        return tuple(sum(f[p,q]*x*y for p,x in tx for q,y in ty) for f in fields)
    for i,j in frontier:
        corners = list(zip(node(i,j),node(i,j+1),node(i+1,j),node(i+1,j+1)))
        certain = all(max(v)<=0 and sum(v)<0 for v in corners)
        possible = all(min(v)<0 for v in corners)
        yield i,j,int(certain),int(possible)
    node.cache_clear()


def audit(data,rows):
    fields,c,a,b,w,unused = data
    den = w.denominator
    fixed = [0]*3
    frontier = product(range(256),repeat=2)
    assert len(rows)==7
    for d,row in enumerate(rows):
        n = 128<<d
        accum = [4*z for z in fixed]
        lo = accum.copy()
        hi = accum.copy()
        boundary = []
        for i,j,l,h in sweep(fields,n,frontier):
            u,v = i>>d,j>>d
            num = int(a[u,v])*w.numerator+int(b[u,v])*(den-w.numerator)
            effects = []
            for bit in (l,h):
                residual = bit-c[v]
                actual = num*residual
                upper = abs(residual)*den
                gap = upper-actual
                assert gap>=0 and (gap==0 or not unused[u,v])
                effects.append((upper,actual,gap))
            for k,(p,q) in enumerate(zip(*effects)):
                lo[k] += min(p,q)
                hi[k] += max(p,q)
                if l==h:
                    accum[k] += p
            if l!=h:
                boundary.append((i,j))
        fixed = accum
        assert tuple(F(t,den*4*n*n) for pair in zip(lo,hi) for t in pair)==row
        for k in range(0,6,2):
            assert row[k]<=row[k+1]
            if d:
                assert rows[d-1][k]<=row[k]<=row[k+1]<=rows[d-1][k+1]
        frontier = ((2*i+s,2*j+t) for i,j in boundary for s,t in product(range(2),repeat=2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    buf = StringIO()
    with redirect_stdout(buf):
        r.report(audit)
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('CovRefine.md').read_text()
