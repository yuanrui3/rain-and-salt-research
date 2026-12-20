"""Optimize over t first and compare the projected one-dimensional pieces."""
from fractions import Fraction as F
from itertools import product

from triangle import optimize


def projected(p,K,l,h):
    a,b,c,d,e,g = map(F,p)
    # Save both straight edges and, when feasible, the stationary point
    # in t for each k. An interior extremum on this last branch has
    # t = -(c+e*k)/(g*k), yielding a quadratic in k after substitution.
    points = [(a,F(0),F(0))]
    def add(k,t):
        if k and min(0,K)<=k<=max(0,K) and l<=t<=h:
            points.append((a+k*(2*b+2*c*t+k*(d+t*(2*e+g*t))),k,t))
    for t in (l,h):
        add(K,t)
        u = d+t*(2*e+g*t)
        if u:
            add(-(b+c*t)/u,t)
    if g:
        candidates = [K]
        if d!=e*e/g:
            candidates.append((c*e/g-b)/(d-e*e/g))
        for k in candidates:
            if k:
                add(k,-(c/k+e)/g)
    return min(points),min(points,key=lambda x:(-x[0],x[1:]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    count = 0
    for coeffs in product(range(-1,2),repeat=5):
        p = (1,*coeffs)
        for k in (F(-8,11),F(8,3)):
            for l,h in [(F(0),F(1)),(F(1,3),F(2,3))]:
                assert optimize(p,k,l,h)==projected(p,k,l,h)
                count += 1
    for sign in (-1,1):
        K,l,h = F(3*sign),F(1,4),F(3,4)
        for index,factor in enumerate((1,-1)):
            p = tuple(factor*x for x in (5,-2*sign,-sign,1,0,1))
            assert optimize(p,K,l,h)==projected(p,K,l,h)
            assert optimize(p,K,l,h)[index]==(0,2*sign,F(1,2))
            count += 1
    print(count,'synthetic quadratic triangles checked')
