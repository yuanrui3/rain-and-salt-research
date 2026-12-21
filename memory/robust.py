"""Exact four-case minimax absolute error with one Lipschitz decoder per night."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations

EDGES = tuple(combinations(range(4),2))
PAIRS = ((0,5),(1,4),(2,3))
TRIANGLES = tuple(tuple(EDGES.index(edge) for edge in combinations(t,2))
                  for t in combinations(range(4),3))


@lru_cache(maxsize=1)
def bases():
    """Precompute twice each nonsingular active-system inverse as integers."""
    rows = [(j,) for j in range(4)] + list(EDGES)
    cases = []
    for active in combinations(range(len(rows)),4):
        a = [[F(j in rows[k]) for j in range(4)] + [F(i==j) for j in range(4)]
             for i,k in enumerate(active)]
        for k in range(4):
            pivot = next((i for i in range(k,4) if a[i][k]),None)
            if pivot is None:
                break
            a[k],a[pivot] = a[pivot],a[k]
            a[k] = [q/a[k][k] for q in a[k]]
            for i in range(4):
                if i != k:
                    a[i] = [v-a[i][k]*u for v,u in zip(a[i],a[k])]
        else:
            inverse = [[2*t for t in row[4:]] for row in a]
            assert all(t.denominator==1 for r in inverse for t in r)
            cases.append(tuple(tuple((int(t),j) for t,j in zip(row,active) if t)
                               for row in inverse))
    return cases


def certificate(weights):
    pairs = tuple(weights[a]+weights[b] for a,b in PAIRS)
    double = max(2*max(pairs), *(sum(weights[i] for i in t) for t in TRIANGLES))
    rhs = (0,0,0,0,*weights)
    for inv in bases():
        e = tuple(sum(a*rhs[j] for a,j in row) for row in inv)
        if min(e)<0 or sum(e)!=double:
            continue
        if all(e[i]+e[j]>=2*w for (i,j),w in zip(EDGES,weights,strict=True)):
            return double, pairs, e
    raise ArithmeticError('no matching primal witness')


def solve(x,y,slope,radius):
    from math import lcm
    x,y = tuple(map(F,x)),tuple(map(F,y))
    r = F(radius)
    if (len(x)!=4 or len(y)!=4 or min(x)<0 or max(x)>1 or max(map(abs,y))>1
            or r<0 or type(slope)!=int or slope < 0):
        raise ValueError('invalid night')
    scale = lcm(*(t.denominator for t in (*x,*y,r)))
    a,b = [tuple(int(t*scale) for t in v) for v in (x,y)]
    rad = int(r*scale)
    intervals = [(max(0,t-rad), min(scale,t+rad)) for t in a]
    weights = []
    for i,j in EDGES:
        li,hi = intervals[i]
        lj,hj = intervals[j]
        sep = max(0,li-hj,lj-hi)
        assert sep == max(0,abs(a[i]-a[j])-2*rad)
        weights.append(max(0,abs(b[i]-b[j])-slope*sep))
    double,pairs,e = certificate(weights)
    # Evaluate an explicit clipped decoder at each interval end in doubled units.
    for i,(u,v) in enumerate(intervals):
        for z in (u,v):
            raw = max(2*b[j]-e[j]-2*slope*max(0,left-z,z-right)
                      for j,(left,right) in enumerate(intervals))
            value = max(-2*scale,min(2*scale,raw))
            assert abs(value-2*b[i]) <= e[i]
    if not rad:
        assert double == 2*max(pairs)
    if not slope:
        median = sorted(b)[1]
        assert double == 2*sum(abs(t-median) for t in b)
    return F(double,8*scale),tuple(F(t,4*scale) for t in pairs),tuple(F(t,2*scale) for t in e)
