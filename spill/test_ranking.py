"""Artificial endpoint, tangent, reversal and heterogeneous-site controls."""
from fractions import Fraction as F

from ranking import LO, HI, MONO, realize, drift, features, moments, value, extremes, classify


def decisions(p,lower=LO):
    (lo,_),(hi,_) = extremes(tuple(map(F,p)),lower)
    return classify(lo,hi)


def independent(poly,low):
    a,b,c = poly
    left = a+b*low+c*low**2
    right = a+b*HI+c*HI**2
    minus = min(left,right)<0
    plus = max(left,right)>0
    zero = left==0 or right==0
    if (b+2*c*low)*(b+2*c*HI)<0:
        disc = b*b-4*a*c
        zero |= disc==0
        minus |= c>0 and disc>0
        plus |= c<0 and disc>0
    if plus and minus:
        return 'mixed'
    if not plus and not minus:
        return 'zero'
    if plus:
        return 'nonnegative' if zero else 'positive'
    return 'nonpositive' if zero else 'negative'


def interpolate(p,q,r):
    # Inputs at -1/2, zero and one.
    c = (4*(p-q)+2*(r-q))/3
    return q,r-q-c,c


def checks():
    from itertools import product
    for poly in product(map(F,range(-5,6)),repeat=3):
        for low in (LO,MONO):
            assert independent(poly,low)==decisions(poly,low)
        assert interpolate(*(value(poly,k) for k in (MONO,0,1)))==poly
    assert decisions((0,0,0))=='zero'
    assert decisions((1,0,0))=='positive'
    assert decisions((0,0,-1))=='nonpositive'
    assert decisions((1,-2,1))=='nonnegative'
    assert decisions((F(3,4),-2,1))=='mixed'
    assert decisions((F(3,5),1,0))=='mixed'
    assert decisions((F(3,5),1,0),MONO)=='positive'
    assert decisions((F(-1,2),-1,0),MONO)=='nonpositive'
    assert decisions((-1,-1,0),MONO)=='negative'
    assert extremes((F(1),F(0),F(0)),LO)==((1,LO),(1,LO))
    assert extremes((F(1),F(-2),F(1)),MONO)[0]==(0,1)
    f = [F(i,8) for i in (7,2,4,3)]
    m = [F(i,4) for i in (3,1,3,1)]
    assert features(f,[0]*4)==(0,0)
    cases = [(f,m),(list(reversed(f)),m),(f,[1]*4)]
    p = moments([features(*pair) for pair in cases])
    by_site = []
    for k in [LO,MONO,F(0),F(1),HI]:
        a,b = realize(k)
        assert F('.18')<=b<=F('.66') and b/a-1==k
        point = [[F('.09')+w*x*((1-x)*a+x*b) for x,w in zip(row,mask,strict=True)]
                 for row,mask in cases]
        s = sum(drift(v)**2 for v in point)/len(cases)
        assert s==a*a*value(p,k)
        by_site.append(s)
    assert sum(by_site)/5==sum(realize(k)[0]**2*value(p,k)
                               for k in [LO,MONO,F(0),F(1),HI])/5


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    checks()
    print('Invented quadratic signs, reversals, mask and multi-site checks passed')
