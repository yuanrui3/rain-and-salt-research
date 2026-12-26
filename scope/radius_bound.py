"""Exact absolute contrast at a common closed per-cell input radius."""
from fractions import Fraction as F


def range_at(anchor, radius, table):
    x, r = F(anchor), F(radius)
    n = len(table)-1
    if not 0 <= x <= 1 or r < 0 or n < 1:
        raise ValueError('Invalid anchor, radius or table')
    def code(t):
        return (2*n*t+1)//2
    lo = code(max(F(0),x-r))
    hi = code(min(F(1),x+r))
    values = list(map(F,table[lo:hi+1]))
    return max(values)-min(values)


def contrast(anchors, radius, tables):
    if len(anchors) != 2 or len(tables) != 2:
        raise ValueError('Two histories required')
    return sum(range_at(x,radius,t) for x,t in zip(anchors,tables))


def shared(anchors, radius, tables):
    """One additive offset per schedule, shared across histories before clipping."""
    if len(anchors) != 2 or len(tables) != 2:
        raise ValueError('Two histories required')
    x = tuple(map(F,anchors))
    r = F(radius)
    if r < 0 or any(not 0 <= a <= 1 for a in x) or any(len(t)<2 for t in tables):
        raise ValueError('Invalid anchor, radius or table')
    offsets = {-r,r}
    for a,t in zip(x,tables):
        n = len(t)-1
        for k in range(n):
            event = F(2*k+1,2*n)-a
            if -r <= event <= r:
                offsets.add(event)

    def value(i,d):
        t = tables[i]
        u = min(F(1),max(F(0),x[i]+d))
        return F(t[(2*(len(t)-1)*u+1)//2])

    differences = [value(0,d)-value(1,d) for d in offsets]
    return max(differences)-min(differences)
