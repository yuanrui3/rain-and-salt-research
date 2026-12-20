"""Exact expected loss differences for a continuous quadrant-bilinear field."""
from fractions import Fraction as Q
from itertools import product

SIGNS = tuple(product((-1,1),repeat=2))
NODES = tuple(product((-1,0,1),repeat=2))


def describe(grid):
    if set(grid)!=set(NODES) or any(type(v) not in (int,Q) for v in grid.values()):
        raise ValueError('expected nine rational values')
    v = {k:Q(x) for k,x in grid.items()}
    o = v[0,0]
    d = {(s,t):v[s,t]-v[s,0]-v[0,t]+o for s,t in SIGNS}
    mu = (v[-1,0]+v[1,0]+v[0,-1]+v[0,1])/4+sum(d.values())/16
    a = sum(s*t*d[s,t] for s,t in SIGNS)/4
    b = sum(s*d[s,t] for s,t in SIGNS)/8
    c = sum(t*d[s,t] for s,t in SIGNS)/8
    h = sum(d.values())/16
    squared = (a*a+b*b+c*c+h*h+2*abs(a*h-b*c))/9
    return mu,(a,b,c,h),squared


def summary(grid):
    mu,(a,b,c,h),squared = describe(grid)
    return {'independent':mu, 'opposite_magnitude':mu-h/3,
            'same_magnitude':mu+h/3, 'same_signed':mu+(a+h)/3,
            'opposite_signed':mu+(-a+h)/3}


def verdict(values):
    lo,hi = min(values),max(values)
    if lo<0<hi:
        return 'reversal'
    if lo==hi==0:
        return 'tied'
    if lo==0 or hi==0:
        return 'touches_zero'
    return 'negative' if hi<0 else 'positive'


def unrestricted(grid,witnesses):
    mu,_,squared = describe(grid)
    values = [mu,*witnesses]
    if any(type(v) not in (Q,int) or (v-mu)**2>squared for v in values):
        raise ArithmeticError('invalid witness expectation')
    if verdict(values)=='reversal':
        return 'reversal'
    if squared<=mu**2:
        return 'tied' if not mu else 'excluded'
    return 'unresolved'
