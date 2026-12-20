"""Exact interpolation from saved intervals. No measured inputs or file access."""
from fractions import Fraction as F
from itertools import combinations


def comparisons(times, convex):
    """The lower endpoint at i must not exceed these weighted ceilings."""
    for j,i in combinations(sorted(times), 2):
        yield i, ((j, F(1)),)
    if convex:
        for j,i,k in combinations(sorted(times), 3):
            yield i, ((j, F(k-i, k-j)), (k, F(i-j, k-j)))


def required(bands, movable, convex):
    """Smallest common expansion of just the movable intervals."""
    if any(lo > hi for lo,hi in bands.values()):
        raise ValueError('reversed interval')
    width, witness = F(0), ()
    for i, terms in comparisons(bands, convex):
        gap = bands[i][0] - sum(w*bands[j][1] for j,w in terms)
        if gap <= 0:
            continue
        weight = F(i in movable) + sum(w for j,w in terms if j in movable)
        if not weight:
            raise ValueError('infeasible fixed intervals')
        if gap/weight > width:
            width = gap/weight
            witness = tuple(sorted([i]+[j for j,_ in terms]))
    return width, witness


def greatest(bands, convex):
    """Intersect all ceilings, including constant and linear interpolation."""
    out = {i:hi for i,(_,hi) in bands.items()}
    for i, terms in comparisons(bands, convex):
        out[i] = min(out[i], sum(w*bands[j][1] for j,w in terms))
    if any(out[i] < bands[i][0] for i in out):
        raise ValueError('infeasible bands')
    t = sorted(out)
    slopes = [F(out[j]-out[i], j-i) for i,j in zip(t, t[1:])]
    assert all(s <= 0 for s in slopes)
    assert not convex or slopes == sorted(slopes)
    return out


def bounds(saved, t, convex):
    """Intersect the inequalities after inserting the unknown singleton at t."""
    if t in saved or not min(saved) < t < max(saved):
        raise ValueError('query must be strictly internal and distinct from saves')
    low, high = saved[max(saved)][0], saved[min(saved)][1]
    for i, terms in comparisons([*saved, t], convex):
        if i == t:
            high = min(high, sum(w*saved[j][1] for j,w in terms))
        elif t in dict(terms):
            fixed = sum(w*saved[j][1] for j,w in terms if j != t)
            low = max(low, (saved[i][0]-fixed)/dict(terms)[t])
    assert low <= high
    return low, high


def reconstruct(saved, queries, convex):
    """Return extrema, minimax radius, greatest optimal path and midpoint flag."""
    saved = {i:(F(a), F(b)) for i,(a,b) in saved.items()}
    required(saved, set(), convex)
    q = list(queries)
    if not q or len(q) != len(set(q)):
        raise ValueError('need distinct queries')
    limits = {i:bounds(saved, i, convex) for i in q}
    radius = max((b-a)/2 for a,b in limits.values())
    bands = {i:(b-radius, a+radius) for i,(a,b) in limits.items()}
    path = greatest({**saved, **bands}, convex)
    middle = {i:((a+b)/2,)*2 for i,(a,b) in limits.items()}
    feasible = required({**saved, **middle}, middle, convex)[0] == 0
    assert max(max(path[i]-a, b-path[i]) for i,(a,b) in limits.items()) == radius
    return limits, radius, path, feasible
