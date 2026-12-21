"""Invented normals only. Compare an explicit moving frame with the chord bound."""
from math import asin, atan2, cos, dist, hypot, isclose, pi, sin, sqrt
from itertools import product


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def add(a,b,s=1):
    return tuple(x+s*y for x,y in zip(a,b,strict=True))


def scale(x,k):
    return tuple(v*k for v in x)


def midpoint(angle):
    return sin(angle),0.,cos(angle)


def tangent(angle,phase):
    return cos(angle)*cos(phase),sin(phase),-sin(angle)*cos(phase)


def construct(t,h,a):
    assert 0 <= h < 2
    centre = scale(midpoint(t),sqrt(1-h*h/4))
    half = scale(tangent(t,a),h/2)
    u,v = add(centre,half),add(centre,half,-1)
    assert abs(hypot(*u)-1)<1e-14 and abs(hypot(*v)-1)<1e-14
    return u,v


def close(x,y):
    assert isclose(x,y,rel_tol=1e-12,abs_tol=1e-13),(x,y)


def check(t,h,k,a,b):
    p,q = midpoint(0),midpoint(t)
    u,v = construct(0,h,a)
    w,z = construct(t,k,b)
    x,y = add(u,v,-1),add(w,z,-1)
    E = dist(x,y)
    # Known frame: the meridian is parameterized by t, so the carried
    # tangent is available without computing a transport from dot products.
    carried = scale(tangent(t,a),h)
    denom = 1+dot(p,q)
    assert denom > 0
    assert dist(carried,add(x,add(p,q),-dot(x,q)/denom)) < 1e-12
    C = dist(carried,y)
    arc_a = scale(tangent(t,a),2*asin(h/2))
    arc_b = scale(tangent(t,b),2*asin(k/2))
    A = dist(arc_a,arc_b)
    diff = -2*dot(x,q)*dot(y,p)/denom
    close(E*E-C*C,diff)
    assert C <= A+1e-12
    assert A <= C/sqrt(1-(max(h,k)/2)**2)+1e-11
    assert max(0,E*E-abs(diff)) <= A*A+1e-11
    assert A*A <= (E*E+abs(diff))/(1-(max(h,k)/2)**2)+1e-11
    return E,C,A


def test():
    r = check(atan2(40,399),.1,.1,0,0)
    s = check(0,.1,.095,0,0)
    close(r[0],.2/sqrt(401))
    close(r[1],0)
    close(r[2],0)
    close(s[0],.005)
    close(s[2],2*(asin(.05)-asin(.0475)))
    assert r[0]>s[0] and r[2]<s[2]
    rev = check(0,.1,.1,0,pi)
    close(rev[2],4*asin(.05))
    counts = [0,0]
    lengths = (0,.005,.2,1.2,1.999)
    phases = (0,pi/5,pi/2,pi)
    for args in product((0,.1,-.3,1.4,3.),lengths,lengths,phases,phases):
        E,C,A = check(*args)
        counts[0] += E>C+1e-10
        counts[1] += C>E+1e-10
    assert min(counts)>0
    print('PASS 2000 invented pairs, opposite alignment signs and ranking reversal')


if __name__ == '__main__':
    test()
