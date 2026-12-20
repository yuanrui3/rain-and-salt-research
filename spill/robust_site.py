"""Exact pointwise minimum moisture contrast from four terrain settings.

For gate bit b, read open and closed access thresholds with other bits all
low and all high. A reading is ((p_low,c_low),(p_high,c_high)).
"""
from fractions import Fraction as F


def candidates(readings):
    (p0,c0),(p1,c1) = readings[0][0],readings[1][1]
    assert p0<=c0 and (p1,c1)==(p0+1,c0+1)
    if p0==c0:
        return None
    pairs = set()
    for (a,b),(x,y) in readings:
        assert p0<=a<=x<=p1 and c0<=b<=y<=c1 and x<=b
        pairs.update(((a,b),(a,y),(x,b),(x,y)))
    return pairs


def contrast(levels,first,p,c):
    """first is the zero-based index of the first common open tick."""
    assert p<=c and 0<=first<=len(levels)
    if any(z>=p for z in levels[first:]):
        return F(0)
    def final(h):
        last = next((j for j in range(first-1,-1,-1) if levels[j]>=h),None)
        return F(0) if last is None else F(1,2**(len(levels)-1-last))
    return final(p)-final(c)


def bounds(readings,levels,first):
    options = candidates(readings)
    if options is None:
        return F(0),None
    values = [contrast(levels,first,*pair) for pair in options]
    return min(values),max(values)
