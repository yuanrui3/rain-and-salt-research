"""Disjoint translations and fractional upper certificates for exchangeable visits."""
from collections import deque
from itertools import product
from calibrate import controls
from cells import envelopes

N = 128


def matching(graph):
    left,right = {},{}
    for start in graph:
        reach = {start}
        parent = {}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v in parent:
                    continue
                parent[v] = u
                if v not in right:
                    while v is not None:
                        u = parent[v]
                        old = left.get(u)
                        left[u],right[v] = v,u
                        v = old
                    queue.clear()
                    break
                if right[v] not in reach:
                    reach.add(right[v])
                    queue.append(right[v])
    seen = set(graph)-left.keys()
    queue = deque(seen)
    hits = set()
    while queue:
        for v in graph[queue.popleft()]:
            hits.add(v)
            assert v in right
            if right[v] not in seen:
                seen.add(right[v])
                queue.append(right[v])
    cover = set(graph)-seen,hits
    assert len(left)==len(right)==sum(map(len,cover))
    return left,cover


def labels(fields):
    aa,bb = [envelopes(f,N//2,-1) for f in (fields[:2],fields[2:])]
    return {(i,j):set(product(range(aa[0][i][j],aa[1][i][j]+1),
                              range(bb[0][i][j],bb[1][i][j]+1)))
            for i,j in product(range(N),repeat=2)}


def solve(regions,source,target,d,upper):
    def cells(tag):
        return {v for v,options in regions.items() if tag in options and (upper or len(options)==1)}
    x,y = cells(source),cells(target)
    r = d+int(upper)
    offsets = list(product(range(-r,r+1),repeat=2))
    graph = {(i,j):[(i+a,j+b) for a,b in offsets if (i+a,j+b) in y] for i,j in sorted(x)}
    return matching(graph)


def report(check=None):
    fields,_,_ = controls()
    regions = labels(fields)
    for d in (4,8):
        for direction,x,y in [('increase',(1,0),(0,1)),('decrease',(1,1),(0,0))]:
            bounds = []
            for upper in (False,True):
                pairs,cover = solve(regions,x,y,d,upper)
                if check:
                    check(fields,regions,x,y,d,upper,pairs,cover)
                bounds.append(len(pairs))
            l,h = bounds
            assert l<=h
            flags = ['feasible' if l*k>=N*N else 'excluded' if h*k<N*N else 'open' for k in (20,10)]
            print(d,direction,l,h,*flags)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
