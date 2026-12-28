"""Dyadic enclosures of elementary functions. All internal endpoints are integers."""
from decimal import Decimal,localcontext
from fractions import Fraction
from functools import lru_cache
from math import isqrt

Q = 1<<90


def up(a,b=Q):
    return -((-a)//b)


@lru_cache(None)
def constant(x):
    v = Fraction(x)*Q
    return v.numerator//v.denominator,up(v.numerator,v.denominator)


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def neg(a):
    return -a[1],-a[0]


def mul(a,b):
    p,q = a
    r,s = b
    values = p*r,p*s,q*r,q*s
    return min(values)//Q,up(max(values))


def inv(a):
    assert a[0]>0
    return Q*Q//a[1],up(Q*Q,a[0])


def root(a):
    assert a[0]>=0
    return isqrt(a[0]*Q),isqrt(a[1]*Q)+1


def clamp(a,lo,hi):
    return tuple(min(hi,max(lo,v)) for v in a)


def exponential(x):
    # Endpoint at x/Q. For y=x/(Q*N), 1+y <= exp(y) <= 1/(1-y).
    N = 1<<36
    assert abs(x)<N*Q
    a,b = Q+x//N,up(Q*Q*N,Q*N-x)
    for _ in range(36):
        a,b = a*a//Q,up(b*b)
    return a,b


def expbox(a):
    return exponential(a[0])[0],exponential(a[1])[1]


def hyperbolic(x):
    lo,hi = exponential(-2*abs(x))
    a,b = Q*(Q-hi)//(Q+hi),up(Q*(Q-lo),Q+lo)
    return (-b,-a) if x<0 else (a,b)


def tanh(a):
    return hyperbolic(a[0])[0],hyperbolic(a[1])[1]


def logpoint(x):
    # For z=1-x/Q <= 1/2 the omitted tail is at most 2*z^41/41.
    assert Q//2<=x<=Q
    z = Q-x
    p = r = z
    a = b = 0
    for i in range(1,41):
        a += p//i
        b += up(r,i)
        p,r = p*z//Q,up(r*z)
    return -b-up(2*r,41),-a


def logbox(a):
    return logpoint(a[0])[0],logpoint(a[1])[1]


def tests():
    with localcontext() as ctx:
        ctx.prec = 70
        def contains(box,v):
            assert box[0]<=Q*v<=box[1],(box,v)
        for i in range(-96,97):
            x = Decimal(i)/8
            a = constant(str(x))
            contains(expbox(a),x.exp())
            contains(tanh(a),((2*x).exp()-1)/((2*x).exp()+1))
            if x>0:
                contains(inv(a),1/x)
                contains(root(a),x.sqrt())
        for i in range(65):
            a = Q//2+i*(Q//128)
            contains(logpoint(a),(Decimal(a)/Q).ln())
        assert mul(constant(-2),constant(3))==constant(-6)
        assert neg((-Q,2*Q))==(-2*Q,Q)
        assert mul((-Q,2*Q),(-2*Q,3*Q))==(-4*Q,6*Q)
        assert expbox((0,0))==(Q,Q)
