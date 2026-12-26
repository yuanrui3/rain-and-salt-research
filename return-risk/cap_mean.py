"""Squared-loss oracle for two scalar or spherical targets under a peak cap."""
from math import asin,atan2,cos,dist,hypot,isfinite,pi,sin


def fraction(p):
    if not isfinite(p) or not 0<=p<=1:
        raise ValueError('Expected a probability')


def clamp(x,lo,hi):
    if lo>hi+1e-13:
        raise ValueError('Infeasible error cap')
    return min(max(x,lo),hi) if lo<=hi else (lo+hi)/2


def scalar(a,b,p,cap):
    fraction(p)
    if not (0<=a<=1 and 0<=b<=1 and 0<=cap<=1):
        raise ValueError('Invalid roughness or cap')
    return clamp(p*a+(1-p)*b,max(0,max(a,b)-cap),min(1,min(a,b)+cap))


def unit(a):
    n = hypot(*a)
    if len(a)!=3 or not isfinite(n) or abs(n-1)>1e-12:
        raise ValueError('Expected a unit normal')
    return tuple(x/n for x in a)


def orientation(a,b,p,cap):
    fraction(p)
    if not 0<=cap<=2:
        raise ValueError('Invalid chord cap')
    u,v = unit(a),unit(b)
    total = hypot(*(x+y for x,y in zip(u,v,strict=True)))
    theta = 2*atan2(dist(u,v),total)
    alpha = 2*asin(cap/2)
    if total==0:
        target = 0 if p>.5 else pi if p<.5 else pi/2
    else:
        # Relative angle about the ordinary geodesic midpoint.
        target = theta/2+atan2((1-2*p)*sin(theta/2),cos(theta/2))
    phi = clamp(target,max(0,theta-alpha),min(theta,alpha))
    if theta==0 or phi==0:
        return u
    if theta==phi:
        return v
    if total==0:
        k = min(range(3),key=lambda j:abs(u[j]))
        t = [0.,0.,0.]
        i,j = (k+1)%3,(k+2)%3
        t[i],t[j] = u[j],-u[i]
        t = tuple(x/hypot(*t) for x in t)
        out = tuple(cos(phi)*x+sin(phi)*y for x,y in zip(u,t,strict=True))
    else:
        # Orthogonal midpoint and difference axes prevent cancellation at small angles.
        d = dist(u,v)
        offset = phi-theta/2
        out = tuple(cos(offset)*(x+y)/total+sin(offset)*(y-x)/d
                    for x,y in zip(u,v,strict=True))
    w = unit(out)
    if max(dist(w,u),dist(w,v))>cap+1e-12:
        raise ArithmeticError('Unresolved cap')
    return w
