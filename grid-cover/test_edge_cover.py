"""Enumerate sets of reachable centers whose balls cover each edge jointly."""
from itertools import combinations,product
from overlap import interior_cover


def exhaustive(d,r):
    n = len(d)
    domain = set(range(n-1))
    allowed = [{k for k in domain if max(row[k],row[k+1])<=r} for row in d]
    for size in range(1,n+1):
        if any(set().union(*subset)==domain for subset in combinations(allowed,size)):
            return size
    return None


def check(changes):
    # Each forecast has two observation times. Changes sharing a boundary
    # may hit both times, both forecasts, or a single observation.
    states = [(0,0,0,0)]
    for change in changes:
        states.append(tuple(x+int(i in change) for i,x in enumerate(states[-1])))
    def distance(x,y):
        return max(sum(a!=b for a,b in zip(x[k:k+2],y[k:k+2],strict=True))
                   for k in (0,2))
    d = [[distance(x,y) for y in states] for x in states]
    for r in range(3):
        size = exhaustive(d,r)
        blocks = interior_cover(len(changes),lambda i:max(j for j,v in enumerate(d[i]) if v<=r))
        if blocks is None:
            assert size is None
            continue
        assert len(blocks)==size
        cursor = 0
        for a,c,b in blocks:
            assert a==cursor and a<=c<=b
            assert all(d[j][c]<=r for j in range(a,b+1))
            cursor = b
        assert cursor==len(changes)


n = 0
for length in range(5):
    for change in product(((0,),(1,),(2,),(3,),(0,1),(0,2)),repeat=length):
        check(change)
        n += 3
print(n,'edge optima checked by unrestricted subsets of center paths')
