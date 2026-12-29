"""Right-closed selectors, including repeated cuts. Synthetic inputs only."""
from fractions import Fraction as F
from bisect import bisect_left
from math import floor,ceil

def compare(edges,grid):
    rounded=[F(floor(x*grid+F(1,2)),grid) for x in edges]
    pieces=sorted(set([F(0),F(1)]+edges+rounded))
    length=F(0)
    def changed(h):
        pick=bisect_left(edges,h)!=bisect_left(rounded,h)
        crossed=[i for i,(a,b) in enumerate(zip(edges,rounded)) if min(a,b)<h<=max(a,b)]
        assert pick==bool(crossed)
        assert abs(bisect_left(edges,h)-bisect_left(rounded,h))==len(crossed)
        return pick
    assert not changed(F(0))
    for left,right in zip(pieces,pieces[1:]):
        assert changed(right)==changed((left+right)/2)
        if changed(right):length+=right-left
    movement=sum(abs(a-b) for a,b in zip(edges,rounded))
    assert length<=movement<=F(len(edges),2*grid)
    if len(set(rounded))==len(edges):assert length==movement
    return rounded,length,movement

# A decoder whose reference is the ideal index fails on every changed heat.
for p in (16,24,32,48):
    m=2**p-1
    edges=[F(2*k+1,2*m) for k in (0,4,8)]
    rounded,length,movement=compare(edges,m)
    assert length==F(3,2*m) and ceil(2*m*length)==3
    assert compare(rounded,m)[1]==0
    compressed,size,travel=compare([F(1,4*m),F(1,3*m)],m)
    assert compressed==[0,0] and size==F(1,3*m)<travel
    assert bisect_left(compressed,0)==0 and bisect_left(compressed,F(1,10*m))==2
print('PASS half-step, stationary and coincident cuts')
