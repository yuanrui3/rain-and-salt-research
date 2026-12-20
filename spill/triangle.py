"""Extrema of a quadratic on a cone section with one vertex at the origin."""
from fractions import Fraction as F


def q(p,k,v):
    a,b,c,d,e,g = p
    return a+2*b*k+2*c*v+d*k*k+2*e*k*v+g*v*v


def optimize(p,K,l,h):
    """Domain between k=0 and K, v=k*t with l<=t<=h. Tie on smaller (k,t)."""
    K,l,h = map(F,(K,l,h))
    if not K or not 0<=l<h<=1:
        raise ValueError('nondegenerate ratio and threshold ranges required')
    p = tuple(map(F,p))
    _,b,c,d,e,g = p
    start,end = sorted((F(0),K))
    candidates = {(F(0),F(0)),(K,l),(K,h)}
    # Edges with fixed t.
    for t in (l,h):
        curvature = d+2*e*t+g*t*t
        if curvature:
            k = -(b+c*t)/curvature
            if start<k<end:
                candidates.add((k,t))
    # Edge with fixed k.
    if g:
        t = -(c+e*K)/(K*g)
        if l<t<h:
            candidates.add((K,t))
    # Vanishing gradient in the interior.
    det = d*g-e*e
    if det:
        k = (e*c-b*g)/det
        v = (e*b-d*c)/det
        if start<k<end and l<v/k<h:
            candidates.add((k,v/k))
    values = [(q(p,k,k*t),k,t) for k,t in candidates]
    return min(values),min(values,key=lambda r:(-r[0],r[1],r[2]))
