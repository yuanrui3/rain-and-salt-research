"""Sharp fixed-frame contrast range for two independent unit normal predictions."""
from math import acos,asin,atan2,dist,fsum,hypot,pi,sin,sqrt


def _range(theta,opposite,a,b):
    if not (0<=a<=2 and 0<=b<=2):
        raise ValueError('Outside the unit sphere domain')
    if a==0 or b==0:
        return a+b,a+b
    alpha,beta = acos(a/2),acos(b/2)
    p,q = asin(a/2),asin(b/2)
    spread = abs(p-q) if p+q<pi/2 else abs(alpha-beta)
    # Use complementary angles when the two errors are small. Subtracting
    # nearly equal right angles can otherwise erase the whole lower bound.
    gap = fsum((p,q,-opposite)) if p+q<pi/2 else fsum((theta,-alpha,-beta))
    lo = max(0.,gap,spread-theta)
    hi = min(pi,fsum((theta,alpha,beta)),fsum((pi,opposite,-spread)))
    def chord(phi):
        return min(a+b,hypot(a-b,2*sqrt(a)*sqrt(b)*sin(phi/2)))
    return chord(lo),chord(hi)


def contrast_bounds(theta,a,b):
    """Reference angle in radians and two endpoint chord lengths."""
    if not 0<=theta<=pi:
        raise ValueError('Outside the angle domain')
    return _range(theta,pi-theta,a,b)


def fixed_frame(u,v,a,b):
    if len(u)!=3 or len(v)!=3 or not all(abs(hypot(*x)-1)<=1e-12 for x in (u,v)):
        raise ValueError('Expected unit normals')
    d = dist(u,v)
    s = hypot(*(x+y for x,y in zip(u,v)))
    return _range(2*atan2(d,s),2*atan2(s,d),a,b)
