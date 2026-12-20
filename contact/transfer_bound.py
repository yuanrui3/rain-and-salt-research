"""Enclose the worst distance to a displaced centre. See Transfer.md."""
from fractions import Fraction as Q
from math import isqrt

from enclose import S, Box


def floor_root(q):
    return isqrt(q.numerator//q.denominator)


def ceil_root(q):
    n,d = q.as_integer_ratio()
    return isqrt((n-1)//d)+1 if n else 0


def square(a,b):
    """Squared distance in scaled units, before division by site count."""
    low = high = 0
    for x,y in zip(a,b,strict=True):
        u,v = x.lo-y.hi,x.hi-y.lo
        low += min(u*u,v*v) if u*v>0 else 0
        high += max(u*u,v*v)
    return low,high


def margins(length,k,low,high,only_endpoints=False):
    """Additive squared error cap, before normalization, in units of S^-2."""
    if k < 0 or length < 0 or low > high:
        raise ValueError('invalid derivative bounds or length')
    if only_endpoints or length == 0 or low >= 0 or high <= 0:
        return Q(0)
    return Q(length)*max(0,2*(high-low)-k*Q(length))/4


def interval(a,b,p,n,extra):
    """Distance to the worse endpoint, enlarged by a squared error bound."""
    if extra < 0 or n <= 0:
        raise ValueError('invalid squared error allowance or normalization')
    x,y = square(a,p),square(b,p)
    return Box(floor_root(Q(max(x[0],y[0]),n)),
               ceil_root((Q(max(x[1],y[1]))+extra)/n))


def decide(two,one):
    d = two-one
    if d.hi*10**9 < -S:
        return 'win'
    if d.lo*10**9 > S:
        return 'loss'
    if max(abs(d.lo),abs(d.hi))*10**9 <= S:
        return 'tie'
    return 'unresolved'
