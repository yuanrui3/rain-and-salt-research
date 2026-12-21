"""Closed integer enclosures for angles. Endpoints represent multiples of 2^-80."""
from functools import lru_cache
from math import isqrt

S = 1 << 80
ZERO = (0,0)
ONE = (S,S)


def plus(a,b):
    return a[0]+b[0], a[1]+b[1]


def minus(a,b):
    return a[0]-b[1], a[1]-b[0]


def times(a,b):
    products = a[0]*b[0], a[0]*b[1], a[1]*b[0], a[1]*b[1]
    return min(products)//S, -((-max(products))//S)


def div(a,k):
    assert k > 0
    return a[0]//k,-((-a[1])//k)


def ratio(a,b):
    assert a[0] >= 0 and b[0] > 0
    return a[0]*S//b[1], -((-a[1]*S)//b[0])


def root(a):
    assert 0 <= a[0] <= a[1]
    return isqrt(a[0]*S), isqrt(a[1]*S)+1


def small_atan(t):
    # Reduce before summing. The next neglected power is below one unit.
    assert 0 <= t[0] <= t[1] <= S//8
    square = times(t,t)
    term, total = t, t
    for k in range(1,14):
        term = times(term,square)
        total = (minus if k%2 else plus)(total,div(term,2*k+1))
    return total[0]-1,total[1]+1


def atan(t):
    # tan(a/2) = tan(a) / (1+sec(a)) for a in [0,pi/2).
    for _ in range(3):
        t = ratio(t, plus(ONE,root(plus(ONE,times(t,t)))))
    a,b = small_atan(t)
    return 8*a,8*b


PI = tuple(4*x for x in atan(ONE))


@lru_cache(maxsize=131072)
def polar(c):
    """Enclose sin(beta), beta for one exact grid cosine c/S."""
    assert -S <= c <= S
    u = (abs(c),)*2
    sine = root(minus(ONE,times(u,u)))
    t = ratio(sine,plus(ONE,u))
    beta = tuple(2*x for x in atan(t))
    return sine, (minus(PI,beta) if c<0 else beta)


def bend(c):
    """Bound sin(beta)-beta*cos(beta) by monotonicity in the cosine."""
    def end(v):
        sine, beta = polar(v)
        return minus(sine,times(beta,(v,v)))
    lo,hi = max(-S,c[0]), min(S,c[1])
    assert lo <= hi
    return end(hi)[0], end(lo)[1]


def vector(raw):
    """Normalize a binary input exactly up to one fixed-point unit per component."""
    r = [float(x).as_integer_ratio() for x in raw]
    assert len(r) == 3
    scale = max(d for _,d in r)
    u = [a*(scale//d) for a,d in r]
    q = sum(t*t for t in u)
    assert q > 0
    out = []
    for t in u:
        k = isqrt((t*S)**2//q)
        out.append((k,k+1) if t >= 0 else (-k-1,-k))
    return tuple(out)


def dot(a,b):
    v = ZERO
    for x,y in zip(a,b,strict=True):
        v = plus(v,times(x,y))
    return v


def quarter(j,n):
    """Enclose cosine and sine at j*pi/(2*n) using square root bisection."""
    assert n > 0 and n & (n-1) == 0 and 0 <= j <= n
    if j == 0:
        return ONE,ZERO
    if j == n:
        return ZERO,ONE
    if 2*j > n:
        a,b = quarter(n-j,n)
        return b,a
    c,_ = quarter(j,n//2)
    return root(div(plus(ONE,c),2)),root(div(minus(ONE,c),2))
