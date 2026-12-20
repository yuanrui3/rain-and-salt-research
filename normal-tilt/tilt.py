"""One material normal shared across a pair of known outward rays."""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'receiver'))
import cone as ri

LIMITS = (0,1,2,5)


@lru_cache(maxsize=None)
def direction(theta, phi):
    return (ri.mul(ri.sin(theta),ri.cos(phi)), ri.mul(ri.sin(theta),ri.sin(phi)),
            ri.cos(theta))


def dot(a,b):
    return ri.add(*(ri.mul(x,y) for x,y in zip(a,b,strict=True)))


@lru_cache(maxsize=None)
def fixed(view):
    w = direction(*view)
    c = dot(direction(30,0),w)
    norm2 = ri.mul((2*ri.S,)*2,ri.add(ri.ONE,c))
    base = ri.add(ri.ONE,ri.neg(ri.sqrt(ri.mul(ri.HALF,ri.add(ri.ONE,c)))))
    return w, norm2, ri.mul(ri.sq(ri.sq(base)),base)


def project(normal,view):
    w,norm2,t = fixed(view)
    u = dot(normal,direction(30,0))
    v = dot(normal,w)
    h = ri.div(ri.sq(ri.add(u,v)),norm2)
    assert all(0 < a <= b < ri.S for a,b in (u,v,h,t))
    return v,h,t


def paired(normal, views=(ri.A,ri.B)):
    (v,h,t),(w,k,r) = (project(normal,view) for view in views)
    assert t[1] < r[0]
    return v,h,w,k


def extreme(gamma,upper):
    normals = ri.cells(gamma) if upper else ri.rays(gamma)
    best, index = F(1), None
    for j,normal in enumerate(normals):
        v,h,w,k = paired(normal)
        av, ah = v[not upper],h[upper]
        bv, bh = w[upper],k[not upper]
        for i in range(ri.N if upper else ri.N+1):
            a = ri.denominator(i,av,ah,not upper)
            b = ri.denominator(i+int(upper),bv,bh,upper)
            if b*best.denominator > a*best.numerator:
                best,index = F(b,a),(j,i)
    return best,index


def bracket(gamma):
    low, ray = extreme(gamma,False)
    high, box = extreme(gamma,True)
    assert 1 <= low <= high
    if gamma == 0:
        assert high == 1
    return low,high,ray,box
