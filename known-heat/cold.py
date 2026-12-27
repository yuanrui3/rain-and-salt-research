"""Feasible heat gaps given the colder branch's thickness at every step."""
from fractions import Fraction as F


def cold_record(heat,steps):
    """Convert (damping, common pulse, optional contrast bounds) into a cold record."""
    h = F(heat)
    record = []
    for factor,pulse,bounds in steps:
        c = F(factor)
        if c<0:
            raise ValueError('negative damping')
        h += F(pulse)
        if h>0:
            h /= 1+c
        record.append((c,max(F(0),-h),bounds))
    return record


def identify(initial,record):
    """Return exact intervals at time zero and each update, or None if inconsistent."""
    low,high = map(F,initial)
    if not 0<=low<=high:
        raise ValueError('invalid starting interval')
    stack = []
    for factor,thickness,obs in record:
        c,q = F(factor),F(thickness)
        if min(c,q)<0:
            raise ValueError('negative damping or thickness')
        if obs is not None:
            a,b = map(F,obs)
            if a>b:
                raise ValueError('reversed contrast interval')
            if a>q:
                return None
            low = max(low,a)
            if b<q:
                high = min(high,b)
            if high<low:
                return None
        def advance(d):
            return d if d<=q else q+(d-q)/(1+c)
        low,high = advance(low),advance(high)
        stack.append((c,q))
    intervals = [(low,high)]
    for c,q in reversed(stack):
        intervals.append(tuple(d+c*max(F(0),d-q) for d in intervals[-1]))
    return intervals[::-1]
