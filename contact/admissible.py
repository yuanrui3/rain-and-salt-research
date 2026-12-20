"""Exact history sets and minimax response estimates for a monotone curve."""
from fractions import Fraction as Q
from math import dist, sqrt


def compatible(rows, values):
    """Intersect affine bands separately for each possible sensor placement."""
    spans = []
    for row in rows:
        lo, hi = Q(0), Q(1)
        for (a,m,r), y in zip(row,values,strict=True):
            if r < 0:
                raise ValueError('negative error')
            if m == 0:
                if abs(y-a) > r:
                    hi = Q(-1)
                continue
            ends = Q(y-a-r,m), Q(y-a+r,m)
            lo = max(lo,min(ends))
            hi = min(hi,max(ends))
        if lo <= hi:
            spans.append((lo,hi))
    merged = []
    for a,b in sorted(spans):
        if merged and a <= merged[-1][1]:
            start, end = merged.pop()
            a,b = start,max(end,b)
        merged.append((a,b))
    return tuple(merged)


def solve(intervals, curve):
    """Return errors for Map, Path and Consistent, then the two parameters."""
    if not intervals:
        raise ValueError('infeasible report')
    a,b = intervals[0][0], intervals[-1][1]
    if a == b:
        return 0., 0., 0., a, a
    left, right = curve(a), curve(b)
    scale = sqrt(len(left))

    def errors(t):
        out = curve(t)
        return dist(out,left)/scale, dist(out,right)/scale

    lo,hi = a,b
    while hi-lo >= Q(1,10**13):
        mid = (lo+hi)/2
        l,r = errors(mid)
        if l*l < r*r:
            lo = mid
        else:
            hi = mid
    t = (lo+hi)/2
    path = max(errors(t))
    if any(l <= t <= r for l,r in intervals):
        error, chosen = path,t
    else:
        prior = max(r for _,r in intervals if r < t)
        after = min(l for l,_ in intervals if l > t)
        error, chosen = min((max(errors(u)),u) for u in (prior,after))
    return dist(left,right)/(2*scale), path, error, t, chosen
