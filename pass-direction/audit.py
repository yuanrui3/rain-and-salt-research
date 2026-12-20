"""Independently enumerate breakpoints and fit the upper envelope at each."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'traffic'))
from verify import certificate


def discrepancies(data,convex,offset):
    # Eliminate observed direction by translating each interval.
    x,lo,hi = zip(*[(t,a-p*offset,b-p*offset) for t,a,b,p in data])
    yield Q(0)
    for j in range(len(x)):
        for i in range(j):
            yield Q(lo[j]-hi[i],2)
            if convex:
                for k in range(j+1,len(x)):
                    rise = Q(hi[k]-hi[i],x[k]-x[i])
                    yield Q(lo[j]-hi[i]-rise*(x[j]-x[i]),2)


def fitted(data,convex,offset):
    x,lo,hi = zip(*[(t,a-p*offset,b-p*offset) for t,a,b,p in data])
    delta,fit = certificate(x,lo,hi,convex)
    for z,(_,a,b,p) in zip(fit,data):
        assert a-delta<=z+p*offset<=b+delta
    return delta


def audit(data,convex):
    zero = list(discrepancies(data,convex,0))
    unit = list(discrepancies(data,convex,1))
    lines = {}
    # Parallel lines have a fixed ordering. Retain just the largest.
    for a,b in zip(zero,unit):
        lines[b-a] = max(lines.get(b-a,a),a)
    knots = {Q(0)}
    for i,j in combinations(lines,2):
        knots.add(Q(lines[i]-lines[j],j-i))
    values = {k:max(c+m*k for m,c in lines.items()) for k in knots}
    delta = min(values.values())
    active = [k for k,v in values.items() if v==delta]
    left = min(active) if min(lines)<0 else None
    right = max(active) if max(lines)>0 else None
    for k in set((min(active),max(active))):
        assert fitted(data,convex,k)==delta
    for edge,step in [(left,-1),(right,1)]:
        base = edge if edge is not None else (min(active) if step<0 else max(active))
        assert (fitted(data,convex,base+step)>delta)==(edge is not None)
    return delta,left,right
