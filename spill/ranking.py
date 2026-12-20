"""Exact sign of a difference of mean squared interactions over a ratio interval."""
from fractions import Fraction as F

LO = F(-8,11)
MONO = F(-1,2)
HI = F(8,3)


def realize(k):
    if not LO<=k<=HI:
        raise ValueError('out of range')
    a = F(66,100) if k<0 else F(18,100)
    return a,a*(1+k)


def drift(y):
    a,b,c,d = y
    return c-d-a+b


def features(f,m):
    return tuple(drift([w*x**power for w,x in zip(m,f,strict=True)]) for power in (1,2))


def moments(points):
    points = [(F(x),F(y)) for x,y in points]
    n = len(points)
    return (sum(x*x for x,y in points)/n,2*sum(x*y for x,y in points)/n,
            sum(y*y for x,y in points)/n)


def value(p,k):
    a,b,c = p
    return a+k*(b+k*c)


def extremes(p,low,high=HI):
    p = tuple(map(F,p))
    _,b,c = p
    candidates = {low,high}
    if c and low<=-b/(2*c)<=high:
        candidates.add(-b/(2*c))
    vals = [(value(p,k),k) for k in candidates]
    return min(vals),min(vals,key=lambda pair:(-pair[0],pair[1]))


def classify(lo,hi):
    if lo>0:
        return 'positive'
    if hi<0:
        return 'negative'
    if lo<0<hi:
        return 'mixed'
    if lo==hi==0:
        return 'zero'
    return 'nonnegative' if hi else 'nonpositive'
