"""Independent label checks, cover certificates and swap verification."""
from itertools import product,permutations
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from test_fields import exact
import visit_budget as a


def tiny():
    for bits in range(512):
        graph = {i:[j for j in range(3) if bits&(1<<(3*i+j))] for i in range(3)}
        best = max(sum(v in graph[i] for i,v in enumerate(p)) for p in permutations(range(3)))
        pairs,(l,r) = a.matching(graph)
        assert len(pairs)==len(set(pairs.values()))==best==len(l)+len(r)
        assert all(i in l or j in r for i in graph for j in graph[i])


def verify(fields,regions,x,y,d,upper,pairs,cover):
    n = 128
    if d==4 and not upper and x==(1,0):
        first,last = (exact(f,n//2,-1) for f in (fields[:2],fields[2:]))
        for i,j in product(range(n),repeat=2):
            states = {(u,v) for u,v in product(range(2),repeat=2)
                      if first[0][i][j]<=u<=first[1][i][j] and last[0][i][j]<=v<=last[1][i][j]}
            assert regions[i,j]==states
    left,right = cover
    X,Y = [{k for k,s in regions.items() if t in s and (upper or s=={t})} for t in (x,y)]
    assert left<=X and right<=Y
    assert len(pairs)==len(set(pairs.values()))==len(left)+len(right)
    cutoff = d+int(upper)
    for (i,j),(u,v) in pairs.items():
        assert (i,j) in X and (u,v) in Y
        assert max(abs(i-u),abs(j-v))<=cutoff
    # Independent sliding rectangle query on right vertices outside the cover.
    grid = [[0]*(n+1) for _ in range(n+1)]
    for i,j in product(range(n),repeat=2):
        grid[i+1][j+1] = grid[i][j+1]+grid[i+1][j]-grid[i][j]+int((i,j) in Y and (i,j) not in right)
    for i,j in X-left:
        l,h = max(0,i-cutoff),min(n,i+cutoff+1)
        b,t = max(0,j-cutoff),min(n,j+cutoff+1)
        assert grid[h][t]-grid[l][t]-grid[h][b]+grid[l][b]==0
    if not upper:
        swap = dict(pairs)
        swap.update({j:i for i,j in pairs.items()})
        assert len(swap)==2*len(pairs)
        assert all(swap[j]==i for i,j in swap.items())
        state = {i:next(iter(regions[i])) for i in swap}
        change = sum(state[i][0]*(state[j][1]-state[i][1]) for i,j in swap.items())
        assert change==(1 if x==(1,0) else -1)*len(pairs)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tiny()
    out = StringIO()
    with redirect_stdout(out):
        a.report(verify)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('VisitBudget.md').read_text()
