"""Exact range for coverage and frost bytes produced from one thickness."""
from fractions import Fraction as F
from bisect import bisect_right


def smooth(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def coverage(x):
    return int(255*smooth(x*F(4,5))+F(1,2))


def frost(x,r):
    return int(F(867,4)*r*smooth(x*F(5,8))+F(1,2))


def bracket(j):
    if j==255:
        return F(8,5),F(8,5)
    lo,hi = F(0),F(5,4)
    for _ in range(40):
        mid = (lo+hi)/2
        if coverage(mid)<=j:
            lo = mid
        else:
            hi = mid
    assert coverage(lo)==j and coverage(hi)==j+1
    assert frost(lo,1)==frost(hi,1)
    return lo,hi


edges = [bracket(j) for j in range(256)]
starts = [0]
for lo,hi in edges:
    starts.append(starts[-1]+1+frost(lo,1))


def pack(j,k):
    if type(j)!=int or type(k)!=int or not 0<=j<=255 or not 0<=k<starts[j+1]-starts[j]:
        raise ValueError('Not a joint byte pair')
    return starts[j]+k


def unpack(rank):
    if type(rank)!=int or not 0<=rank<starts[-1]:
        raise ValueError('Invalid rank')
    j = bisect_right(starts,rank)-1
    return j,rank-starts[j]
