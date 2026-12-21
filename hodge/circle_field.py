"""Bounds given only decoded normals, flags and single-site error lengths."""
from math import fsum,hypot,sqrt,isfinite
from error_circle import circle

POLE = (0.,0.,1.)
MARGIN = 1e-12


def diff(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def known(a,b,flag_a,flag_b,r):
    for v in (a,b):
        if len(v)!=3 or not all(map(isfinite,v)) or abs(hypot(*v)-1)>1e-12:
            raise ValueError('expected unit normals')
    if flag_a not in (0,1) or flag_b not in (0,1):
        raise ValueError('invalid flags')
    if flag_a==flag_b:
        if r is not None:
            raise ValueError('radius only at single flags')
        return -hypot(*diff(a,b))**2 if flag_a else 0.,None
    if r is None:
        raise ValueError('missing radius')
    e,m = (diff(a,POLE),b) if flag_a else (diff(b,POLE),a)
    low,high,z = circle(e,m,r)
    return 0.,(hypot(*e),r,low,high,z)


def bounds(rows):
    """Use a list of 221 (unmarked, marked, first flag, second flag, r)."""
    if len(rows)!=221:
        raise ValueError('expected 221 sites')
    constants,unknown = zip(*(known(*row) for row in rows))
    one = [v for v in unknown if v is not None]
    k = fsum(constants)
    e = fsum(x[0]**2 for x in one)
    r = fsum(x[1]**2 for x in one)
    pooled = (k-e+2*sqrt(e*r))/221
    lengths = (k-e+2*fsum(x[0]*x[1] for x in one))/221
    low = (k+fsum(x[2] for x in one))/221
    high = (k+fsum(x[3] for x in one))/221
    assert low<=high+1e-14 and high<=lengths+1e-14 and lengths<=pooled+1e-14
    smaller = sum(x[3]<-MARGIN for x in one)
    larger = sum(x[2]>MARGIN for x in one)
    below = sum(x[4]<=0 for x in one)
    return (k,e,r,pooled,lengths,low,high),(
        len(one),smaller,larger,len(one)-smaller-larger,below)
