"""Outward integer bounds for all ratios on the selected angular grid."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import isqrt

S = 10**48
N = 2048
ANGLES = tuple(product((45,60,70),range(0,181,30)))


def up(p,q):
    return -((-p)//q)


def root(lo,hi):
    # Inputs and outputs have the same scale S.
    assert 0<=lo<=hi
    return isqrt(lo*S), 1+isqrt(hi*S-1) if hi else 0


def cosine70():
    # x = cos(70 degrees) solves 6x-8x^3 = sqrt(3), increasing on [0,1/2].
    a,b = 0,S//2
    while b-a>1:
        m = (a+b)//2
        if (6*m*S*S-8*m**3)**2 < 3*S**6:
            a = m
        else:
            b = m
    return a,b


U = root(3*S//4,3*S//4)
VIEW = {45:root(S//2,S//2),60:(S//2,S//2),70:cosine70()}
COS = {0:(S,S),30:U,60:VIEW[60],90:(0,0)}
for p in (120,150,180):
    lo,hi = COS[180-p]
    COS[p] = (-hi,-lo)


def geometry(key):
    theta,phi = key
    l,h = VIEW[theta]
    s,t = root(S-up(h*h,S), S-l*l//S)
    # c = uv + sin(view) cos(phi)/2. The azimuth cosine may be negative.
    terms = [i*j for i in (s,t) for j in COS[phi]]
    c0 = (2*U[0]*l+min(terms))//(2*S)
    c1 = up(2*U[1]*h+max(terms),2*S)
    h0 = (U[0]+l)**2//(2*(S+c1))
    h1 = up((U[1]+h)**2,2*(S+c0))
    e,f = root((S+c0)//2,up(S+c1,2))
    assert 0<h0<=h1<S and 0<e<=f<S
    t0,t1 = (S-f)**5//S**4,up((S-e)**5,S**4)
    assert 0<t0<=t1<S
    return (l,h),(h0,h1),(t0,t1)


@lru_cache(maxsize=None)
def terms(key):
    (l,h),(m,n),fresnel = geometry(key)
    result = []
    for k in range(N+1):
        remain = N-k
        b0,b1 = S-up(remain*n,N),S-remain*m//N
        # C(v) = v + sqrt(a + (1-a)v^2), increasing in v.
        r0,r1 = root((k*S*S+remain*l*l)//(N*S),up(k*S*S+remain*h*h,N*S))
        result.append((b0,b1,l+r0,h+r1))
    return result,fresnel


@lru_cache(maxsize=None)
def envelope(i,j):
    if i==j:
        return S,S
    left,fi = terms(i)
    right,fj = terms(j)
    f0,f1 = max(S,fi[0]*S//fj[1]),max(S,up(fi[1]*S,fj[0]))
    low,high = S,S
    last_b,last_c = 0,0
    for (p,q,r,s),(t,u,v,w) in zip(left,right):
        # Ratio of distribution terms and ratio of masking/denominator terms.
        b0,b1 = t*t*S//(q*q), up(u*u*S,p*p)
        c0,c1 = v*S//s,up(w*S,r)
        low = max(low,b0*c0*f0//(S*S))
        high = max(high,up(max(b1,last_b)*max(c1,last_c)*f1,S*S))
        last_b,last_c = b1,c1
    assert S<=low<=high
    return low,high


def error(i,j,yi,yj):
    if not all(isinstance(y,F) and y>0 for y in (yi,yj)):
        raise ValueError('positive rational observations required')
    lo,hi = envelope(i,j)
    def needed(m):
        a,b = yi*S, yj*m
        return max(F(0),(a-b)/(a+b))
    lower,upper = needed(hi),needed(lo)
    assert 0<=lower<=upper<1
    return lower,upper
