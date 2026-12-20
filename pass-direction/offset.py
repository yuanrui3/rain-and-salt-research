"""Project pairs of constraints to eliminate one signed direction offset."""
from fractions import Fraction as F
from itertools import combinations


def constraints(data, convex):
    # Each record contains a pass, interval endpoints and a binary flag.
    assert len(data)>=2
    assert all(i[0]<j[0] for i,j in zip(data,data[1:]))
    assert all(p in (0,1) and a<=b for _,a,b,p in data)
    yield F(0),F(0),()
    for (i,_,high,p),(j,low,_,q) in combinations(data,2):
        yield F(low-high,2),F(p-q,2),(i,j)
    if convex:
        for left,mid,right in combinations(data,3):
            i,_,high,p = left
            j,low,_,q = mid
            k,_,last,r = right
            a = F(k-j,k-i)
            yield (low-a*high-(1-a)*last)/2,(a*p+(1-a)*r-q)/2,(i,j,k)


def solve(data,convex):
    rules = list(constraints(data,convex))
    rising = [(a,b,w) for a,b,w in rules if b>0]
    falling = [(a,b,w) for a,b,w in rules if b<0]
    candidates = [(a,(w,)) for a,b,w in rules if not b]
    for a,b,w in rising:
        for c,d,z in falling:
            candidates.append(((b*c-d*a)/(b-d),(w,z)))
    delta,witness = max(candidates,key=lambda t:t[0])
    lo = max(((delta-a)/b for a,b,_ in falling),default=None)
    hi = min(((delta-a)/b for a,b,_ in rising),default=None)
    assert lo is None or hi is None or lo<=hi
    return delta,lo,hi,witness
