"""Closed-form envelope checks for regular projected rings."""
from fractions import Fraction as F


def distance(a,phase):
    r=(a-phase)%1
    return min(r,1-r)


def edges(m,rate):
    assert 1<=m<=3 and 0<=rate<=F(1,8)
    return F(2*m-1,8)-rate/4,F(2*m+1,8)+rate/4


def check():
    slope=F(1,8)
    assert distance(F(63,4),0)==distance(F(1,4),0)==F(1,4)
    assert distance(F(63,4),F(1,2))==F(1,4)
    assert (distance(0,0)+distance(F(1,2),0))/2==F(1,4)
    assert [edges(m,slope) for m in (1,2,3)]==[(F(a,32),F(b,32)) for a,b in ((3,13),(11,21),(19,29))]
    assert edges(2,0)[1]==edges(3,0)[0]
    eps=F(1,64)
    # All azimuth slots in a ring are translates by integer units.
    for k in range(4):
        a=F(k%2,2)
        u=F(2*k+1,8)
        higher_estimate=F(5,8)-slope*distance(a,0)+eps
        lower_estimate=F(5,8)+slope*distance(a,0)
        assert (u<higher_estimate)==(k<3)
        assert (u<lower_estimate)==(k<2)
    assert edges(2,slope)[1]-(edges(3,slope)[0]+eps)==F(3,64)
    assert edges(3,slope)[0]-edges(1,slope)[1]==F(3,16)
    # A hit on ring 2 and miss on ring 0 at azimuth zero are incompatible.
    assert F(5,8)-F(1,8)>slope*distance(0,0)
    print('PASS seam, constant case, adjacent reversal 3/64, separated margin 3/16')


if __name__=='__main__':
    assert __debug__
    check()
