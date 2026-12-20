"""Floating implementation for well-scaled synthetic harmonic measurements."""
from dataclasses import dataclass
from math import asin, atan2, expm1, isfinite, log, log1p, pi, sqrt


@dataclass(frozen=True)
class Reading:
    target: complex
    reference: complex
    e: float
    f: float

    def __post_init__(self):
        t,r = abs(self.target),abs(self.reference)
        if (not all(map(isfinite,(t,r,self.e,self.f))) or not 0<=self.e<t
                or not 0<=self.f<r or (self.e/t)**2+(self.f/r)**2>=1):
            raise ValueError('need nonzero coefficients with sufficiently small raw errors')

    def interval(self):
        t,r = abs(self.target),abs(self.reference)
        margin = log(t)-log(r)
        return (margin+log1p(-self.e/t)-log1p(self.f/r),
                margin+log1p(self.e/t)-log1p(-self.f/r))

    def peak(self):
        a,b = self.interval()
        return (a+b)/2

    def width(self,x):
        a,b = self.interval()
        if not a<=x<=b:
            raise ValueError('outside magnitude range')
        # 4*m*t*r*sin(w/2)^2 = (r^2-f^2)*(m-lo)*(hi-m)
        t,r = abs(self.target),abs(self.reference)
        factor = (1+self.f/r)*(1+self.e/t)
        ratio = factor*(-expm1(a-x))*(-expm1(x-b))
        return 2*asin(.5*sqrt(ratio))

    def permits(self,q):
        return abs(self.target-q*self.reference)<=self.e+abs(q)*self.f


def gap(left,right):
    unit = lambda z:z/abs(z)
    rotation = (unit(left.target)*unit(right.reference)
                *unit(left.reference).conjugate()*unit(right.target).conjugate())
    return abs(atan2(rotation.imag,rotation.real))


def diagonal(left,right):
    a,b = left.interval()
    c,d = right.interval()
    low,high = max(a,c),min(b,d)
    if low>high:
        return None
    val = lambda x:left.width(x)+right.width(x)
    for _ in range(100):
        p = low+(high-low)/3
        q = high-(high-low)/3
        if p<=low or q>=high or p>=q:
            break
        if val(p)<val(q):
            low = p
        else:
            high = q
    return max(val(low),val(high),val((low+high)/2))


def decide(left,right,beta):
    """Floating diagnostic for ordinary scales. Abstain close to a boundary."""
    if not 0<=beta<=pi:
        raise ValueError('invalid relative angle')
    eps = 1e-10
    u,v = left.peak(),right.peak()
    required = gap(left,right)-beta
    room = left.width(u)+right.width(v)-required
    if room < -eps:
        return 'inconsistent'
    tie = diagonal(left,right)
    if tie is not None and tie>required+eps:
        return 'tie possible'
    if abs(room)<=eps or (tie is not None and abs(tie-required)<=eps):
        return 'boundary'
    a,b = left.interval()
    c,d = right.interval()
    if tie is None and max(c-b,a-d)<=eps:
        return 'boundary'
    return 'increase' if v>u else 'decrease'
