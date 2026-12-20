"""Synthetic exact check of the ambiguity in a two-coordinate decomposition."""
from fractions import Fraction as F
from itertools import product


def sub(a,b):
    return a[0]-b[0],a[1]-b[1]


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]


def rot(a):
    return -a[1],a[0]


def value(p):
    x,r = p
    return F(17,20)*r*x*x*(3-2*x)


def gradient(p,q,k):
    # Averaged coordinate increments on the unit square plus an even correction.
    x,r = p
    y,t = q
    base = (F(17,40)*(r+t)*(3*(x+y)-2*(x*x+x*y+y*y)),
            F(17,40)*(x*x*(3-2*x)+y*y*(3-2*y)))
    a = sub(q,p)
    return add(base,tuple(dot(a,k)*u for u in rot(a)))


def check():
    grid = list(product((F(0),F(1,2),F(1)),repeat=2))
    zero = grid[0]
    paths = list(product(grid,repeat=2))
    count = [0,0]
    for (p,q),(v,w) in product(paths,repeat=2):
        a,b = sub(q,p),sub(w,v)
        k = add(a,b)
        det = dot(rot(a),b)
        def terms(c):
            g,h = gradient(p,q,c),gradient(v,w,c)
            assert g==gradient(q,p,c) and h==gradient(w,v,c)
            assert dot(g,a)==value(q)-value(p) and dot(h,b)==value(w)-value(v)
            if p==q:
                x,r = p
                assert g==(F(17,20)*6*r*x*(1-x),F(17,20)*x*x*(3-2*x))
            return dot(add(g,h),sub(a,b))/2,dot(sub(g,h),add(a,b))/2
        change,other = sub(terms(k),terms(zero))
        assert change==-other==-det*dot(k,k)/2
        assert bool(change)==bool(det)
        count[bool(det)] += 1
    print('PASS',count[0],'collinear and',count[1],'independent pairs')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
