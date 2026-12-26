"""Rational bounds on the largest closed heat interval for every clock time."""
from bisect import bisect_right
from fractions import Fraction as Q
from pathlib import Path
from math import floor
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]/'heat-replay'))
from intervals import exponential


def bracket_exp(z):
    # Compress outward to avoid large denominators in the greedy loop.
    scale = 10**38
    lo,hi = exponential(z,48)
    return Q(floor(lo*scale),scale),Q(-floor(-hi*scale),scale)


def make_cap(m,horizon,a,b,events):
    if not (type(m)==int and m>0 and a>0 and 0<b*horizon<=3600):
        raise ValueError('Invalid grid or clock bounds')
    if not all(isinstance(x,Q) for x in [a,b,*[x for event in events for x in event]]):
        raise TypeError('Require exact coefficients and event bounds')
    previous = Q(0)
    for lo,hi in events:
        if not previous<lo<=hi<horizon:
            raise ArithmeticError('Event order unresolved')
        previous = hi
    scale = a*m/b
    starts = []
    minima = []
    # Later events expire earlier. Negated expiry indices are sorted.
    for (l0,h0),(l1,h1) in zip(events,events[1:]):
        low = bracket_exp(b*(horizon-h1)/3600)[0]
        high = bracket_exp(b*(horizon-l1)/3600)[1]
        p = min(m,floor(scale*(low-1)))
        q = min(m,floor(scale*(high-1)))
        if p!=q:
            raise ArithmeticError('Horizon eligibility unresolved')
        starts.append(-p)
        # x is a feasible starting index iff x<=p, i.e. -p<=-x.
        left = bracket_exp(b*(l1-h0)/3600)[0]
        right = bracket_exp(b*(h1-l0)/3600)[1]
        if minima:
            left = min(left,minima[-1][0])
            right = min(right,minima[-1][1])
        minima.append((left,right))
    assert starts==sorted(starts)
    def cap(x):
        if type(x)!=int or not 0<=x<=m:
            raise ValueError('Unrepresentable start')
        count = bisect_right(starts,-x)
        if count==0:
            return m
        lo,hi = minima[count-1]
        l = min(m,x+floor((scale+x)*(lo-1)))
        h = min(m,x+floor((scale+x)*(hi-1)))
        if l!=h:
            raise ArithmeticError('Right endpoint unresolved')
        return l
    return cap


def greedy(m,caps,limit):
    if not caps or m<1 or limit<1:
        raise ValueError('Empty design')
    edges = [0]
    while edges[-1]<m:
        if len(edges)>limit:
            return 'over budget',edges
        x = edges[-1]
        y = min(cap(x) for cap in caps)
        if y==x:
            return 'blocked cell',edges
        assert x<y<=m
        edges.append(y)
    return 'fits',edges
