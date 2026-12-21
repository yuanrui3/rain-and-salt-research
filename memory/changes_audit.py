"""Charge each changing code once, when the first cut hits its interval."""
from bisect import bisect_left


def backward(nights,budgets):
    readings = sorted(set(x for pair in nights for row in pair for x in row))
    size = len(readings)
    # A threshold at rank t separates ranks low and high iff low < t <= high.
    obligations = [[] for _ in readings]
    costs = [[] for _ in readings]
    for p,q in nights:
        for a,b in ((p[0],q[0]),(p[1],q[1])):
            obligations[bisect_left(readings,min(a,b))].append(bisect_left(readings,max(a,b)))
        for x,y in (p,q):
            costs[bisect_left(readings,min(x,y))].append(bisect_left(readings,max(x,y)))
    limit = min(size-1,max((v for v in budgets if v is not None),default=0))
    # Each suffix is indexed by remaining cuts. The final column has no limit.
    rows = [[None]*(limit+2) for _ in readings]
    active = [0]*(size+1)
    last = size
    for i in reversed(range(size)):
        for deadline in obligations[i]:
            last = min(last,deadline)
        for high in costs[i]:
            for cut in range(i+1,high+1):
                active[cut] += 1
        if last==size:
            rows[i] = [(0,0)]*(limit+2)
            continue
        for cut in range(i+1,last+1):
            for k,(suffix,best) in enumerate(zip(rows[cut][:-2]+[rows[cut][-1]],rows[i][1:],strict=True),1):
                if suffix is not None:
                    option = (active[cut]+suffix[0],1+suffix[1])
                    if best is None or option<best:
                        rows[i][k] = option
    return {b:rows[0][-1 if b is None else min(limit,b)] for b in budgets}
