"""Geometry enclosures for the fixed A/B comparison, in integer units of 10^-39."""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt

S = 10**39
N = 2048
RADII = (F(0),F(41,40),F(41,20))
A,B = (45,0),(70,60)


def ceil(a,b):
    return -((-a)//b)


def scaled(x):
    n,d = x.numerator*S,x.denominator
    return n//d,ceil(n,d)


def add(*args):
    return sum(t[0] for t in args),sum(t[1] for t in args)


def neg(a):
    return -a[1],-a[0]


def mul(a,b):
    vals = [v*w for v in a for w in b]
    return min(vals)//S,ceil(max(vals),S)


def sq(a):
    lo,hi = a
    return (0 if lo<=0<=hi else min(lo*lo,hi*hi)//S,ceil(max(lo*lo,hi*hi),S))


def sqrt(a):
    lo,hi = a
    assert 0<=lo<=hi
    return isqrt(lo*S),1+isqrt(hi*S-1) if hi else 0


def div(a,b):
    assert a[0]>=0 and b[0]>0
    return a[0]*S//b[1],ceil(a[1]*S,b[0])


ONE = (S,S)
HALF = (S//2,S//2)


def atan_inverse(n):
    result = F(0)
    for i in range(36):
        result += F((-1)**i,(2*i+1)*n**(2*i+1))
    return result,result+F(1,73*n**73)


def pi():
    # Machin identity with alternating-series remainder intervals.
    a,b = atan_inverse(5)
    c,d = atan_inverse(239)
    return 16*a-4*d,16*b-4*c


@lru_cache(maxsize=None)
def cos(angle):
    x = F(angle)%360
    if x>180:
        x = 360-x
    if x>90:
        return neg(cos(180-x))
    if x==90:
        return 0,0
    lo,hi = pi()
    rad = scaled(x*lo/180)[0],scaled(x*hi/180)[1]
    y = sq(rad)
    product = value = ONE
    for k in range(1,26):
        p,q = mul(product,y)
        den = 2*k*(2*k-1)
        product = p//den,ceil(q,den)
        value = add(value,neg(product) if k%2 else product)
        if k==24:
            upper = value[1]
    return value[0],upper


def sin(angle):
    return cos(90-angle)


def cells(g):
    if g==0:
        yield (0,0),(0,0),ONE
        return
    radius = sin(g)
    limit = sq(radius)[1]
    cuts = [mul(radius,scaled(F(k,6))) for k in range(-6,7)]
    edges = [(a[0],b[1]) for a,b in zip(cuts,cuts[1:])]
    for x in edges:
        for y in edges:
            low,high = add(sq(x),sq(y))
            if low>limit:
                continue
            z = sqrt((S-min(high,limit),S-low))
            yield x,y,(max(cos(g)[0],z[0]),z[1])


def rays(g):
    yield (0,0),(0,0),ONE
    if g:
        angle = g*F(99,100)
        for k in range(16):
            bearing = F(360*k,16)
            x = mul(sin(angle),cos(bearing))
            y = mul(sin(angle),sin(bearing))
            z = cos(angle)
            assert add(sq(x),sq(y))[1]<sq(sin(g))[0] and z[0]>cos(g)[1]
            yield x,y,z


def projection(view,box):
    theta,phi = view
    x,y,z = box
    assert all(lo<=hi for lo,hi in box)
    # w = z n + x e_theta + y e_phi.
    v = add(mul(z,cos(theta)),neg(mul(x,sin(theta))))
    wx = add(mul(add(mul(z,sin(theta)),mul(x,cos(theta))),cos(phi)),
             neg(mul(y,sin(phi))))
    u = cos(30)
    c = add(mul(HALF,wx),mul(u,v))
    h = div(sq(add(u,v)),mul((2*S,2*S),add(ONE,c)))
    t = add(ONE,neg(sqrt(mul(HALF,add(ONE,c)))))
    assert 0<v[0]<=v[1]<S and 0<h[0]<=h[1]<S and 0<t[0]<=t[1]<S
    return v,h,mul(sq(sq(t)),t)


def denominator(k,v,h,upper):
    # Return P times S^3 rounded out. First round each factor independently.
    remain = N-k
    square = k*S*S+remain*v*v
    if upper:
        b = S-remain*h//N
        root = 1+isqrt((square-1)//N)
    else:
        b = S-ceil(remain*h,N)
        root = isqrt(square//N)
    assert b>0 and v>0
    return b*b*(v+root)


def extreme(g,upper):
    support = list(cells(g) if upper else rays(g))
    left,right = ([projection(k,w) for w in support] for k in (A,B))
    assert max(t[1] for _,_,t in left)<min(t[0] for _,_,t in right)
    # Upper ratio takes lower P on A and upper P on B. Reverse to
    # certify a constructive lower witness using the finite set of rays.
    aa = [(v[not upper],h[upper]) for v,h,_ in left]
    bb = [(v[upper],h[not upper]) for v,h,_ in right]
    best = (F(1),None)
    for k in range(N if upper else N+1):
        p,i = min((denominator(k,v,h,not upper),i) for i,(v,h) in enumerate(aa))
        q,j = max((denominator(k+int(upper),v,h,upper),j) for j,(v,h) in enumerate(bb))
        if q*best[0].denominator>p*best[0].numerator:
            best = F(q,p),(k,i,j)
    return best


def bracket(g):
    lower,witness = extreme(g,False)
    upper,box = extreme(g,True)
    assert 1<=lower<=upper
    if g==0:
        assert upper==1
    return lower,upper,witness,box
