"""Rational tests of uniform preference and joint reversal on width strips."""
from fractions import Fraction as F
from math import comb
from itertools import product
from isolate import poly, value, bernstein, inside, layers

Z, U = F(0), F(1)
N = 2**20


def at(g,p,q):
    return sum(value(column,p)*q**j for j,column in enumerate(g))


def line(g,slope,offset):
    # Substitute q = slope*p + offset.
    out = [Z]*5
    for j,column in enumerate(g):
        for i,c in enumerate(column):
            for k in range(j+1):
                out[i+k] += c*comb(j,k)*slope**k*offset**(j-k)
    return poly(out)


def vertical(g):
    return tuple(poly(j*v for v in g[j]) for j in range(1,len(g)))


def strict(p,a,b):
    """Independent Sturm verification of a positive lower bound."""
    return (value(p,a)>0 and value(p,b)>0 and
            (len(p)<2 or a==b or not inside(next(layers(p)),a,b)))


def tensor(g,a=Z,b=U,c=Z,d=U):
    # Convert first p, then q. Pad all columns to the same degree.
    n = max(1,max(map(len,g)))
    cols = [bernstein(p+(Z,)*(n-len(p)),a,b) for p in g]
    control = [bernstein(row,c,d) for row in zip(*cols)]
    # Recover the function by direct evaluation of the Bernstein basis at
    # an independent unisolvent grid on the box.
    def basis(k,x):
        return [comb(k,i)*x**i*(1-x)**(k-i) for i in range(k+1)]
    for i,j in product(range(n),range(len(g))):
        u,v = F(i,max(1,n-1)), F(j,max(1,len(g)-1))
        weights = product(basis(n-1,u),basis(len(g)-1,v))
        reconstructed = sum(x*y*z for (x,y),z in zip(weights,sum(control,[])))
        assert reconstructed==at(g,a+u*(b-a),c+v*(d-c))
    return sum(control,[])


def certify(g,sign,depth=0,a=Z,b=U,c=Z,d=U):
    if not g:
        return False
    if min(sign*x for x in tensor(g,a,b,c,d))>0:
        return True
    if depth>=12 or any(sign*at(g,i,j)<=0 for i,j in product((a,b),(c,d))):
        return False
    m,n = (a+b)/2,(c+d)/2
    return all(certify(g,sign,depth+1,*x,*y)
               for x,y in product(((a,m),(m,b)),((c,n),(n,d))))


def direction(g):
    h = vertical(g)
    for sign in (-1,1):
        if certify(h,sign):
            # Linear in q. Recheck both endpoint curves by Sturm counts.
            assert len(h)<=2
            for q in (Z,U):
                assert strict(poly(sign*v for v in line(h,Z,q)),Z,U)
            return sign
    return 0


def segments(width,side):
    # side=1 means q >= p. Minimize a decreasing function at q=min(1,p+r).
    assert side in (-1,1) and 0<=width<=1
    if side==1:
        return [(Z,1-width,U,width),(1-width,U,Z,U)]
    return [(Z,width,Z,Z),(width,U,U,-width)]


def search(curves,a,b,joint=False,depth=0):
    """Seek all negative (joint) or one nonpositive (one curve).

    A returned None certifies exclusion over the closed interval. Strict
    witnesses need no approximate sign decisions. Unknown boxes stop the run.
    """
    assert len(curves)==1 or joint
    for x in (a,b,(a+b)/2):
        vals = [value(p,x) for p in curves]
        if (max(vals)<0 if joint else vals[0]<=0):
            return x
    for p in curves:
        if not p:
            if joint:
                return None
            continue
        lower = min(bernstein(p,a,b))
        if lower>0:
            assert strict(p,a,b)
            return None
        if joint and lower==0:
            # Nonnegative throughout. Validate positive interior and endpoints.
            assert value(p,a)>=0 and value(p,b)>=0
            assert len(p)==1 or a==b or not inside(next(layers(p)),a,b)
            return None
    if depth>=80:
        raise ArithmeticError('unresolved interval')
    m = (a+b)/2
    left = search(curves,a,m,joint,depth+1)
    if left is not None:
        return left
    return search(curves,m,b,joint,depth+1)


def witness(gs,radius,side,joint):
    for a,b,u,v in segments(radius,side):
        curves = [line(g,u,v) for g in gs]
        p = search(curves,a,b,joint)
        if p is not None:
            q = u*p+v
            assert 0<=p<=1 and 0<=q<=1 and 0<=side*(q-p)<=radius
            vals = [at(g,p,q) for g in gs]
            assert max(vals)<0 if joint else vals[0]<=0
            return p,q
    return None


def bracket(gs,side,joint=False):
    # Require a shared monotone direction before reducing the strip.
    if not all(direction(g)==-side for g in gs):
        raise ArithmeticError('endpoint reduction unavailable')
    lo,hi = 0,N
    assert witness(gs,Z,side,joint) is None
    hit = witness(gs,U,side,joint)
    if hit is None:
        return None
    while hi-lo>1:
        mid = (lo+hi)//2
        test = witness(gs,F(mid,N),side,joint)
        if test is None:
            lo = mid
        else:
            hi,hit = mid,test
    assert witness(gs,F(lo,N),side,joint) is None
    return lo,hi,*hit
