"""Exact pencil-and-paper identities for the manufactured forcing examples."""
from fractions import Fraction as F
from math import exp


def readings(a,b,c,z):
    return a*(1-z)**2+2*b*z*(1-z)+c*z*z


def check():
    h = F(1,2)
    # The Bernstein inverse is affine, including extrapolations.
    for triple in ((0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,1,1),(h,h/2,1)):
        l,m,r = [readings(*triple,z) for z in (F(0),h,F(1))]
        assert (l,2*m-(l+r)*h,r)==triple
    # Integral of z(1-z)(2z-1) is -z²(1-z)²/2.
    def anomaly(x):
        return 48*(-x*x/2+x**3-x**4/2)
    assert anomaly(F(0))==anomaly(F(1))==0
    assert anomaly(h)==-F(3,2)
    assert 0.01027<48-49*exp(-1/48)<0.01028
    # On the first half C differs from A by z²-z/2.
    for z in (F(0),h,F(1)):
        assert readings(h,h/2,1,z)==h+z*z-z/2==h+max(0,2*z-1)**2/2
    assert 24*(h*h/4-h**3/3)==h
    print('PASS quadratic sensor inverse, mass anomaly, step order and prefix deficit')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
