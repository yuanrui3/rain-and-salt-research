"""Independent certificate for the relative order of heat cuts and bin edges."""
from fractions import Fraction as Q
from functools import lru_cache
from intervals import exponential,orders


def bracket_map(a,b,degree,places):
    # Cache at individual times and delays. The ratio of positive enclosures
    # keeps both bounds rational even when exp arguments nearly coincide.
    scale = 10**places
    @lru_cache(maxsize=None)
    def at(x):
        return exponential(b*x/3600,degree)

    def mapped(time,interval):
        l,h = interval
        if not 0<=l<=h<=time:
            raise ArithmeticError('Outside nonnegative countdowns')
        x,y = at(time)
        bottom = a*(x/at(h)[1]-1)/b
        top = a*(y/at(l)[0]-1)/b
        return Q(int_floor(bottom*scale),scale),Q(-int_floor(-top*scale),scale)
    return mapped


def int_floor(q):
    return q.numerator//q.denominator


def certify(a,b,levels,times,roots,groups,degree=32,places=26):
    mapped = bracket_map(a,b,degree,places)
    intervals = []
    for left,right,events in groups:
        joint = []
        for k,c,j in events:
            t = times[k]
            low,high = roots[c][j]
            assert (t-high,t-low)==(left,right)
            joint.append(mapped(t,(low,high)))
        intervals.append((max(x for x,y in joint),min(y for x,y in joint)))
    slots = orders(intervals,levels)
    uncertainty = 2*sum((y-x for x,y in intervals),Q(0))
    if uncertainty>=Q(1,10**10):
        raise ArithmeticError('Length uncertainty too large')
    return intervals,slots,uncertainty
