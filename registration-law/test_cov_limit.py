"""Direct worst residual sums and balanced small-grid enumeration."""
from fractions import Fraction as F
from itertools import combinations,product
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
from test_fields import exact
import cov_limit as a


def check(fields,n,fitted):
    lo,hi = exact(fields,n,-1)
    for bound,rows,cols in fitted.values():
        value = 0
        for i,j in product(range(2*n),repeat=2):
            p = int(rows[i])+int(cols[j])
            value += max(abs(lo[i][j]-p),abs(hi[i][j]-p))
        assert F(value,8*n*n)==bound
    assert fitted['column'][0]==min(t[0] for t in fitted.values())<F(1,10)


def small():
    for n in (2,4):
        rows = [tuple(1 if j in ids else -1 for j in range(n))
                for ids in combinations(range(n),n//2)]
        patterns = [g for g in product(rows,repeat=n) if all(sum(c)==0 for c in zip(*g))]
        assert len(patterns)=={2:2,4:90}[n]
        for step in range(3):
            lo = [[int((i+j)%2==0 and (i+j>=step)) for j in range(n)] for i in range(n)]
            hi = [[max(lo[i][j],int(i<step)) for j in range(n)] for i in range(n)]
            bound = min(item[0] for item in a.fit(lo,hi).values())
            best = max(F(sum(hi[i][j] if g[i][j]>0 else -lo[i][j]
                             for i,j in product(range(n),repeat=2)),2*n*n) for g in patterns)
            assert 0<=best<=bound
            if step==0:
                assert best==bound==F(1,4)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    small()
    out = StringIO()
    with redirect_stdout(out):
        a.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('CovLimit.md').read_text()
