"""Two certificates for common representatives under monotone trace changes."""
from bisect import bisect_left
from pathlib import Path
import sys
from construct import codes,greedy
from certificate import runs,verify
from overlap import interior_cover
sys.path.append(str(Path(__file__).resolve().parents[1]/'forecast-branch'))
from cover import reach
from audit_cover import windows


def ranges(path,branches,r):
    n = len(path)
    left = [0]*(n+1)
    right = [n]*(n+1)
    for b in branches:
        L = windows(path,b,r)
        rev = windows(path[::-1],b,r)
        left = list(map(max,left,L))
        right = list(map(min,right,(n-x for x in reversed(rev))))
    assert all(a<=i<=b for i,(a,b) in enumerate(zip(left,right,strict=True)))
    return left,right


def edge_optimum(left,right,last):
    blocks = interior_cover(len(left)-1,last)
    upper = -1
    count = 0
    for i,low in enumerate(left[1:]):
        if low>right[i]:
            assert blocks is None
            return None
        if low>upper:
            count += 1
            upper = right[i]
    assert blocks is not None and len(blocks)==max(1,count)
    for i,c,j in blocks:
        assert left[j]<=c<=right[i]
    return len(blocks)


def solve(path,branches,r,intervals,m,inspect=None):
    left,right = ranges(path,branches,r)
    def last(i):
        j = reach(path,i,branches,r)
        assert right[i]==j
        return j
    edge = edge_optimum(left,right,last)
    labels = codes(intervals,m)
    cells = runs(intervals,m)
    table,fail = greedy(path,labels,m,last)
    verify(table,fail,cells,m,left,right)
    hit = sum(not off for _,off in labels)
    attainable = sorted({h for _,_,h in cells})
    missed = len(path)+1-len(attainable)
    if not hit:
        if fail is None:
            assert edge is not None and len(table)>=edge
        if not missed:
            assert (edge is None)==(fail is not None)
            if edge is not None:
                assert len(table)==edge
    if fail is None:
        if inspect is not None:
            inspect(table,hit)
        return edge,hit,missed,len(table),None
    a,b = next((a,b) for k,a,b in cells if k==fail)
    lo,hi = left[b],right[a]
    j = bisect_left(attainable,lo)
    prior = attainable[j-1] if j else None
    following = attainable[j] if j<len(attainable) else None
    assert prior is None or prior<lo
    assert following is None or following>hi
    return edge,hit,missed,None,(fail,a,b,lo,hi,prior,following)
