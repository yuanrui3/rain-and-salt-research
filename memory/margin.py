"""Exact bottleneck gaps. No density or noise distribution assumptions."""
from fractions import Fraction as F
from bisect import bisect_right
from changes import partition
from stable import validate


def index(nights):
    validate(nights)
    levels = sorted(set(F(v) for p in nights for h in p for v in h))
    return levels,[b-a for a,b in zip(levels,levels[1:])]


def feasibility(nights,levels,gaps,allowed,cap):
    # A compressed rank labels one run of readings that cannot be separated.
    starts = [0]+[i for i,g in enumerate(gaps,1) if allowed(g)]
    rank = {x:F(bisect_right(starts,i)-1,len(starts)) for i,x in enumerate(levels)}
    groups = [tuple(tuple(rank[v] for v in h) for h in pair) for pair in nights]
    answer = partition(groups,[cap])[cap]
    if answer is None:
        return None
    cost,path = answer
    return cost,tuple(starts[j] for j in path)


def optimum(nights,cap,limit):
    levels,gaps = index(nights)
    candidates = sorted(set(gaps))
    lo,hi = -1,len(candidates)
    result = None
    while hi-lo>1:
        mid = (lo+hi)//2
        g = candidates[mid]
        current = feasibility(nights,levels,gaps,lambda v:v>=g,cap)
        if current is not None and current[0]<=limit:
            result = current
            lo = mid
        else:
            hi = mid
    if result is None:
        return None
    g = candidates[lo]
    boundary = feasibility(nights,levels,gaps,lambda v:v>g,cap)
    assert boundary is None or boundary[0]>limit
    assert min(gaps[i-1] for i in result[1])==g
    return g,result,boundary


def unrestricted(nights):
    levels,gaps = index(nights)
    rank = {x:i for i,x in enumerate(levels)}
    def width(a,b):
        i,j = sorted((rank[a],rank[b]))
        return max(gaps[i:j],default=F())
    return min(width(a,b) for u,v in nights for a,b in zip(u,v,strict=True))


def holds(levels,path,radius):
    cuts = [(levels[i-1]+levels[i])/2 for i in path]
    def label(v):
        return bisect_right(cuts,min(1,max(0,v)))
    return all(label(v-radius)==label(v)==label(v+radius) for v in levels)


def precision(gap):
    if gap<=0:
        raise ValueError('positive gap required')
    b = 0
    while gap*(1<<b)<=1:
        b += 1
    return b
