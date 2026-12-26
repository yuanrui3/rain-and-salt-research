"""Compare all synthetic table variants with a dense exact rational oracle."""
from fractions import Fraction as Q
from layout import active,convert,ideal,point
from segments import check,index,stream
from differences import history,delta,verify
from lengths import bounds,witness

# Every cut, midpoint and rounded endpoint falls on a multiple of 1/420.
# Every open interval therefore contains a point on the 1/840 grid.
cuts = [point(Q(i,10)) for i in range(1,10)]
blocks = [(0,(1,)*3,2),(3,(3,)*3,3),(4,(4,)*3,4),
          (5,(6,)*3,7),(8,(8,)*3,9)]
base = ideal(cuts,blocks)
branches = [[(0,0),(2,0),(4,1),(5,2),(7,3)],
            [(1,1),(2,2),(3,3),(4,4),(6,0),(8,4)],
            [(0,1),(1,2),(2,3),(5,4),(6,1),(8,2)]]


def slow(points,edge_bits,center_bits):
    # Store integers computed from the known decimal input, independently
    # of the layout helpers and binary searches.
    def rounded(h,p):
        if p is None:
            return h
        levels = 2**p-1
        return min((Q(i,levels) for i in range(levels+1)),key=lambda x:(abs(x-h),-x))
    edges = [rounded(Q(j+1,10),edge_bits) for _,_,j in blocks]
    reps = [rounded(Q(2*c[0]+1,20),center_bits) for _,c,_ in blocks]
    def trace(b,h):
        values = [9]*5
        for t,k in b:
            if h>Q(t+1,10):
                values[k] -= 1
        return values
    failed = set()
    used = set()
    peaks = [0]*3
    for i,h in enumerate(points):
        code = next(j for j,e in enumerate(edges) if h<=e)
        used.add(code)
        for b,changes in enumerate(branches):
            x,y = trace(changes,h),trace(changes,reps[code])
            error = sum(u!=v for u,v in zip(x,y,strict=True))
            peaks[b] = max(peaks[b],error)
            if error>1:
                failed.add(i)
    return sorted(used),peaks,Q(len(failed-{0}),840),0 in failed


def fast(table):
    failures = []
    zero = False
    peaks = []
    for changes in branches:
        boundaries = [cuts[i] for i,k in changes]
        check(boundaries,table)
        at = index(boundaries)
        initial = [(25,9)]*5
        state = initial.copy()
        events = []
        for t,k in changes:
            old = state[k]
            state[k] = 25,old[1]-1
            events.append([(k,old,state[k])])
        rows = history(initial,events)
        peak = 0
        for left,right,i,j in stream(boundaries,table):
            sample = point(witness(left,right))
            assert at(sample)==i
            saved = at(table[j][1])
            changed = delta(events,i,saved)
            verify(rows,events,i,saved,changed)
            peak = max(peak,len(changed))
            if len(changed)>1:
                if left==right:
                    zero = True
                else:
                    failures.append((left,right))
        peaks.append(peak)
    low,high = bounds(failures)
    assert low==high
    return active(table),peaks,low,zero


points = [Q(i,840) for i in range(841)]
count = 0
for e in (None,1,2,3):
    for c in (None,1,2,3):
        assert fast(convert(base,e,c))==slow(points,e,c)
        count += 1
print(count,'invented tables matched 841 exact queries in three branches')
