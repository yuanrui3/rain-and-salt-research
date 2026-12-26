"""Exact all-time oracle for small grids with arbitrary monotone delays."""
from bisect import bisect_right


def validate(horizon,branches):
    if not branches or horizon<=0:
        raise ValueError('Expected forecasts and a positive horizon')
    m = len(branches[0][0])-1
    for delays,events in branches:
        if m<1 or len(delays)!=m+1 or delays[0]!=0:
            raise ValueError('Inconsistent grid')
        for seq in (delays,events):
            if any(x>=y for x,y in zip(seq,seq[1:])):
                raise ValueError('Not strictly increasing')
        if events and (events[0]<=0 or events[-1]>=horizon):
            raise ValueError('Invalid event extent')
    return m


def cap_at(horizon,delays,events,left):
    stop = bisect_right(events,horizon-delays[left])
    if stop<2:
        return len(delays)-1
    gap = min(events[j]-events[j-1] for j in range(1,stop))
    return bisect_right(delays,delays[left]+gap)-1


def partition(horizon,branches):
    m = validate(horizon,branches)
    edges = [0]
    while edges[-1]<m:
        r = min(cap_at(horizon,d,e,edges[-1]) for d,e in branches)
        if r==edges[-1]:
            return None
        edges.append(r)
    return edges
