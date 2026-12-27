"""Exact phase lengths for two quantized observations with a common offset."""
from collections import defaultdict
from fractions import Fraction as F
from math import floor


def different(a,b,u):
    return floor(a+u)!=floor(b+u)


def intervals(a,b):
    lo,hi=sorted((a,b))
    assert hi-lo<1
    left=F(floor(lo)+1)-hi
    right=F(floor(lo)+1)-lo
    if lo==hi:
        return []
    if left>=0:
        return [(left,right)]
    return [(x,y) for x,y in [(F(0),right),(1+left,F(1))] if x<y]


def sweep(pairs):
    events=defaultdict(int)
    events[F(0)]=events[F(1)]=0
    for a,b in pairs:
        for x,y in intervals(a,b):
            assert 0<=x<y<=1
            events[x]+=1
            events[y]-=1
    edges=sorted(events)
    count=0
    parts=[]
    for x,y in zip(edges,edges[1:]):
        count+=events[x]
        for offset in [x,(x+y)/2]:
            assert count==sum(different(a,b,offset) for a,b in pairs)
        if parts and parts[-1][2]==count:
            parts[-1]=(parts[-1][0],y,count)
        else:
            parts.append((x,y,count))
    assert count+events[F(1)]==0
    integral=sum((y-x)*n for x,y,n in parts)
    assert integral==sum(abs(a-b) for a,b in pairs)
    return parts,integral


def tests():
    a,b,c,d=[F(i,8) for i in range(1,5)]
    assert intervals(F(1),F(1))==[]
    assert intervals(F(1),F(1)+a)==[(1-a,1)]
    assert intervals(F(1)-a,F(1)+a)==[(0,a),(1-a,1)]
    for pairs,peak in [([(a,b),(c,d)],1), ([(a,d),(b,c)],2),
                       ([(a,b),(b,c)],1), ([(a,a+F(1,2**80))],1)]:
        parts,_=sweep(pairs)
        assert max(n for x,y,n in parts)==peak
    assert sweep([])==([(0,1,0)],0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
