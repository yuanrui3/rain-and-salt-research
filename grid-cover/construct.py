"""Common representatives and upper endpoints chosen on the same integer grid."""
from fractions import Fraction
from bisect import bisect_left,bisect_right


def codes(intervals,m):
    """Each strictly interior cut maps to (floor(m*x), nonintegral)."""
    if type(m)!=int or m<=0:
        raise ValueError('Invalid grid')
    labels = []
    previous = 0
    for a,b in intervals:
        if not (isinstance(a,Fraction) and isinstance(b,Fraction)):
            raise TypeError("Cut bounds must be exact fractions")
        if not previous<a<=b<1:
            raise ArithmeticError('Ordering unavailable')
        previous = b
        lo,hi = a*m,b*m
        if int(lo)!=int(hi) or (int(lo)==lo and lo<hi):
            raise ArithmeticError('Cannot certify relation to grid')
        labels.append((int(lo),lo!=int(lo)))
    return labels


def greedy(path,labels,m,last):
    """last(i) is the furthest path index compatible with i to its right."""
    if len(path)!=len(labels) or labels!=sorted(labels):
        raise ValueError('Inconsistent ranks')
    n = len(path)
    def grid_cap(i):
        return m if i==n else labels[i][0]
    out = []
    edge = -1
    while edge<m:
        # First state after the old endpoint. An exact cut there is crossed.
        i = bisect_right(labels,(edge,False))
        q = grid_cap(last(i))
        # At a center on a cut we still see the earlier path.
        center = bisect_left(labels,(q,False))
        stop = last(center)
        end = grid_cap(stop)
        if stop<i or end<=edge:
            return out,edge+1
        out.append((end,q))
        edge = end
    return out,None
