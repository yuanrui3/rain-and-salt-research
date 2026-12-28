"""Rational Bernstein bounds on an RMS difference over one quadratic piece."""
from fractions import Fraction as F
from math import comb
from clip_segments import value


def controls(p,l,r):
    a,b,c = p
    return value(p,l),a*l*r+F(b*(l+r),2)+c,value(p,r)


def mul(a,b):
    return [sum(a[i]*b[k-i]*comb(2,i)*comb(2,k-i)
                for i in range(max(0,k-2),min(k,2)+1)) for k in range(5)]


def separated(a,b,h2):
    assert a>=0 and b>=0 and h2>0
    s = a+b-h2
    return s>0 and s*s>4*a*b


def locate(a,b,h2,l,r,depth=0):
    """Return a witness, False for exclusion, or None for unresolved."""
    assert l<r
    mid = F(l+r,2)
    if separated(value(a,mid),value(b,mid),h2):
        return mid
    u,v = controls(a,l,r),controls(b,l,r)
    s = [x+y-h2 for x,y in zip(u,v)]
    if max(s)<=0:
        return False
    # Products omit the common positive denominator binom(4,k) per index.
    if all(x<=4*y for x,y in zip(mul(s,s),mul(u,v))):
        return False
    if depth>=30:
        return None
    left = locate(a,b,h2,l,mid,depth+1)
    if left is not None and left is not False:
        return left
    right = locate(a,b,h2,mid,r,depth+1)
    if right is False and left is None:
        return None
    return right


def fixtures():
    zero = (0,0,0)
    assert locate((0,0,4),(0,0,1),1,0,2) is False
    assert locate((0,0,9),(0,0,1),1,0,2)==1
    assert locate((-1,2,1),zero,F(3,2),0,2)==1
    assert locate((-1,2,1),zero,2,0,2) is False
    for p in ((1,-2,3),(-2,8,3),(0,1,7)):
        for q in ((3,4,5),(0,2,8)):
            l,r = F(1,3),F(7,4)
            coeff = mul(controls(p,l,r),controls(q,l,r))
            for i in range(11):
                t = F(i,10)
                u = l+(r-l)*t
                assert sum(z*t**k*(1-t)**(4-k) for k,z in enumerate(coeff))==value(p,u)*value(q,u)


if __name__=='__main__':
    fixtures()
