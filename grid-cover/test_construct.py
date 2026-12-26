"""Direct set cover of elementary grid cells by explicit synthetic traces."""
from fractions import Fraction as Q
from itertools import product,combinations
from construct import codes,greedy
from certificate import runs,verify
from overlap import interior_cover


def states(path):
    current = [0]*4
    result = [tuple(current)]
    for changes in path:
        for k in changes:
            current[k] += 1
        result.append(tuple(current))
    return result


def distance(x,y):
    return max(sum(x[k]!=y[k] for k in pair) for pair in ((0,1),(2,3)))


def direct(path,cuts,m,r):
    traces = states(path)
    def at(t):
        return traces[sum(x<t for x in cuts)]
    points = sorted(set(cuts)|{Q(i,m) for i in range(m+1)})
    cells = [[] for _ in range(m+1)]
    for p in points:
        # Include both endpoints and one point in every open interval.
        cells[-((-p*m)//1)].append(at(p))
    for x,y in zip(points,points[1:]):
        p = (x+y)/2
        cells[-((-p*m)//1)].append(at(p))
    allowed = []
    for j in range(m+1):
        rep = at(Q(j,m))
        allowed.append({i for i,cell in enumerate(cells)
                        if all(distance(s,rep)<=r for s in cell)})
    domain = set(range(m+1))
    fail = domain-set().union(*allowed)
    if fail:
        return None,min(fail),allowed
    for k in range(1,m+2):
        if any(set().union(*group)==domain for group in combinations(allowed,k)):
            return k,None,allowed
    raise AssertionError('Unexpected uncovered domain')


def check(path,cuts,m,r):
    traces = states(path)
    def last(i):
        return max(j for j,t in enumerate(traces) if distance(traces[i],t)<=r)
    labels = codes([(x,x) for x in cuts],m)
    records,failure = greedy(path,labels,m,last)
    cells = runs([(x,x) for x in cuts],m)
    left = [min(j for j,y in enumerate(traces) if distance(x,y)<=r) for x in traces]
    right = [last(i) for i in range(len(traces))]
    verify(records,failure,cells,m,left,right)
    optimum,missing,allowed = direct(path,cuts,m,r)
    assert failure==missing
    start = 0
    for end,q in records:
        assert start<=end<=m and set(range(start,end+1))<=allowed[q]
        start = end+1
    if failure is None:
        assert len(records)==optimum and start==m+1
    else:
        assert start==failure
    shared = interior_cover(len(path),last)
    if all(off for _,off in labels):
        if failure is None:
            assert shared is not None and len(shared)<=len(records)
        if m==7:  # All cuts are sixths and every class has a grid point.
            assert (shared is None)==(failure is not None)
            if shared is not None:
                assert len(shared)==len(records)
    return records,failure


for interval in [(Q(1,3),Q(2,5)),(Q(1,4),Q(1,3))]:
    try:
        codes([interval],3)
    except ArithmeticError:
        pass
    else:
        raise AssertionError('Uncertain grid coincidence accepted')

n = 0
for length in range(4):
    for cuts in combinations([Q(i,6) for i in range(1,6)],length):
        for path in product(((0,),(1,),(2,),(0,2),(2,3)),repeat=length):
            for m in (1,2,3,5,7):
                for r in (0,1):
                    check(path,cuts,m,r)
                    n += 1
print(n,'exact grid problems verified against unrestricted center subsets')

# Exact coincidence can save a record. Two observations alternate
# across five changes. Radius one permits three consecutive paths per record.
path = [(0,),(1,),(0,),(1,),(0,)]
cuts = [Q(i,6) for i in range(1,6)]
assert len(check(path,cuts,6,1)[0])==2
assert len(check(path,cuts,7,1)[0])==3
