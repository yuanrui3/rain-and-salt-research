from itertools import combinations
from windows_all import partition


def allowed(branches,H,l,r):
    # Inspect the two event counters at every change of either replay.
    for d,events in branches:
        times = {0,H}|{s+d[i] for i in (l,r) for s in events if s+d[i]<=H}
        for t in times:
            a,b = (sum(s+d[i]<=t for s in events) for i in (l,r))
            if a-b>1:
                return False
    return True


def exhaustive(H,branches):
    m = len(branches[0][0])-1
    for n in range(m):
        for inner in combinations(range(1,m),n):
            edges = (0,*inner,m)
            if all(allowed(branches,H,l,r) for l,r in zip(edges,edges[1:])):
                return n+1
    return None


assert partition(8,[([0,3],[1,4])])==[0,1]
assert partition(8,[([0,4],[1,4])]) is None
assert partition(8,[([0,1,5],[6,7])]) is None
assert partition(8,[([0,1,5],[6,7.5])])==[0,1,2]
cases = 0
for m in range(1,6):
    for tail in combinations(range(1,7),m):
        for size in range(5):
            for events in combinations(range(1,7),size):
                base = ((0,*tail),events)
                for branches in ([base],[base,(tuple(range(m+1)),(1,3,5))]):
                    result = partition(7,branches)
                    assert exhaustive(7,branches)==(None if result is None else len(result)-1)
                    if result is not None:
                        assert all(allowed(branches,7,l,r) for l,r in zip(result,result[1:]))
                    cases += 1
for bad in [[],[([0,1],[1,1])],[([0,0],[])],[([0,1],[7])]]:
    try:
        partition(7,bad)
    except ValueError:
        continue
    raise AssertionError('Malformed branch accepted')
print('PASS',cases,'complete clock and partition checks')
