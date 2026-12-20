"""Exact certificate plus independent numerical checks of constructed readings."""
from fractions import Fraction as F
from math import atan2, cos, degrees, dist, hypot, radians, sin

from phase import U,V,center,chord,critical,midpoint,quotient


def atan_bracket(t):
    assert 0<t<1
    partial = sum((-1)**n*t**(2*n+1)/(2*n+1) for n in range(20))
    return partial,partial+t**41/41


def rotated(s):
    c = (1-s*s)/(1+s*s)
    h = 2*s/(1+s*s)
    return 41*c+F(9,5)*h,F(9,5)*c-41*h


def margin(s):
    x,y = rotated(s)
    gap = (x-40)**2+y*y-4
    assert gap*25*(1+s*s)==6-7200*s+164006*s*s
    return gap


def certificate():
    # First root in s = tan(2 delta). The polynomial decreases on this interval.
    low,high = F(0),F(1,1000)
    assert 2*164006*high<7200 and margin(low)>0>margin(high)
    for _ in range(46):
        t = (low+high)/2
        if margin(t)>0:
            low = t
        else:
            high = t
    assert margin(low)>0>=margin(high)
    # Machin's formula and alternating series bound all degree conversions.
    a,b = atan_bracket(F(1,5))
    c,d = atan_bracket(F(1,239))
    lo = 90*atan_bracket(low)[0]/(16*b-4*c)
    hi = 90*atan_bracket(high)[1]/(16*a-4*d)
    assert F('0.02434446828')<lo<hi<F('0.02434446829')
    assert abs(degrees(critical())-float(lo))<1e-11
    # If |4 delta| <= alpha, the rotated center lies between angles 0
    # and 2 alpha. Rays meeting the first disk satisfy |tan phi| < 1/39.
    x,y = F(41),F(9,5)
    assert (x*x-y*y)**2>F('40.8')**2*(x*x+y*y)
    assert 4*x*x*y*y<F('3.6')**2*(x*x+y*y)
    assert 1599>39**2 and F('40.8')-40>F('3.6')/39
    # At the larger rational correction the common midpoint is interior.
    # Move a short distance along that ray in both directions to reverse order.
    p,q = rotated(F(1,1000))
    a,b = (p+40)/2,q/2
    u,v = 1+F(1,100000),1-F(1,100000)
    assert (u*a-40)**2+(u*b)**2<1 and (v*a-p)**2+(v*b-q)**2<1
    assert u>v>0
    return lo,hi


def measurements():
    for z in (1+2j,-.2j,7-4j):
        for theta in (-.05,.2,1.4):
            phase = complex(cos(4*theta),sin(4*theta))
            assert abs(quotient(.625*z*phase,z)-40*phase)<1e-12
    try:
        quotient(1,0)
    except ValueError:
        pass
    else:
        raise AssertionError('zero reference accepted')
    for w in (U,V):
        assert abs(hypot(*w)-40.5)<1
    # Same-ray witnesses at unchanged alignment.
    assert dist(U,(40,1))==1 and dist(V,(41,41/40))<1
    t = critical()
    m = midpoint(t)
    assert abs(dist(m,U)-1)<1e-12 and abs(dist(m,center(t))-1)<1e-12
    for angle,sign in ((-.025,1),(-.02,1),(0,1),(.02,1),(.025,-1)):
        rotated_center = center(radians(angle))
        assert sign*(dist(U,rotated_center)-2)>0
    # Check common-ray ordering independently on both sides of zero.
    count = 0
    for i in range(-20,21):
        w = center(t*i/21)
        for j in range(-300,301):
            x,y = chord(U,j/10000),chord(w,j/10000)
            if x and y:
                assert x[1]<y[0]
                count += 1
    assert count>0
    for value in (.025,.03):
        delta = radians(value)
        phi = atan2(*reversed(midpoint(delta)))
        x,y = chord(U,phi),chord(center(delta),phi)
        assert max(x[0],y[0])<min(x[1],y[1])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    certificate()
    measurements()
    print('Threshold certified between 0.02434446828 and 0.02434446829 degrees')
