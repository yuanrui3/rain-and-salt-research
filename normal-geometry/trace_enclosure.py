"""Enclose a negative exponential and invert monotone threshold tests."""
from fractions import Fraction as Q


def decay(x,terms=20):
    if not 0<=x<=1 or terms<2 or terms%2:
        raise ValueError('Expected a unit argument and positive even degree')
    term = total = Q(1)
    for k in range(1,terms+1):
        term *= -x/Q(k)
        total += term
    return total-term*x/(terms+1),total


def smooth(x):
    t = max(Q(0),min(Q(1),x))
    return t*t*(3-2*t)


def invert(compare,limit,tolerance):
    lo,hi = Q(0),Q(limit)
    if tolerance<=0 or limit<0 or compare(lo)>0:
        raise ValueError('Invalid inversion problem')
    if compare(hi)<0:
        return None
    if compare(lo)==0:
        return lo,lo
    if compare(hi)==0:
        return hi,hi
    while hi-lo>tolerance:
        x = (lo+hi)/2
        sign = compare(x)
        if sign==0:
            return x,x
        if sign>0:
            hi = x
        else:
            lo = x
    assert compare(lo)<0<compare(hi)
    return lo,hi
