"""Check the four conservation identities and dual witnesses."""
from itertools import product,permutations
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from test_visit_budget import verify
import visit_directed as model


def tiny():
    for state in product(list(product(range(2),repeat=2)),repeat=4):
        base = sum(a*b for a,b in state)
        for p in permutations(range(4)):
            diff = sum(state[i][0]*state[j][1] for i,j in enumerate(p))-base
            for row in zip(*(model.scores(state[i],state[j]) for i,j in enumerate(p))):
                assert sum(row)==diff
                assert -row.count(-1)<=diff<=row.count(1)
    cycle = [(1,0),(0,1),(0,0)]
    assert sum(model.scores(x,y)[0] for x,y in zip(cycle,cycle[1:]+cycle[:1]))==1
    assert sum(model.scores(y,x)[0] for x,y in zip(cycle,cycle[1:]+cycle[:1]))==0


def check(fields,regions,r,sign,k,start,end,pairs,cover,lower):
    if k==0:
        verify(fields,regions,(1,int(sign<0)),(0,int(sign>0)),r,False,*lower)
    # Direct event membership from the required direction of each crossing.
    up = int(sign>0)
    src,dst = [((1,1-up),(None,up)),((0,up),(None,1-up)),
               ((up,None),(1-up,1)),((1-up,None),(up,0))][k]
    def allowed(mask):
        return {v for v,S in regions.items() if any(
            (mask[0] is None or mask[0]==a) and (mask[1] is None or mask[1]==b)
            for a,b in S)}
    assert start==allowed(src) and end==allowed(dst)
    L,R = cover
    assert L<=start and R<=end
    assert len(pairs)==len(set(pairs.values()))==len(L)+len(R)
    assert len(lower[0])<=len(pairs)
    w = r+1
    for (i,j),(u,v) in pairs.items():
        assert (i,j) in start and (u,v) in end and max(abs(i-u),abs(j-v))<=w
    # For each row union all uncovered target columns into a bit mask.
    rows = [0]*128
    for i,j in end-R:
        rows[i] |= 1<<j
    for i in range(128):
        mask = 0
        for row in rows[max(0,i-w):i+w+1]:
            mask |= row
        for j in range(128):
            if (i,j) in start and (i,j) not in L:
                assert not mask & ((1<<(j+w+1))-(1<<max(0,j-w)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tiny()
    out = StringIO()
    with redirect_stdout(out):
        model.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('VisitDirected.md').read_text()
