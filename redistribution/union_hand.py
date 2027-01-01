"""Scalar identities from the fixed-total two-visit example."""
from fractions import Fraction as F


def score(a,b,c):
    assert a+b+c==1
    return 2*(a+b)-1,2*(a+c)-1


if __name__=='__main__':
    assert __debug__
    # Adjacent alternating polynomials bracket the exponential.
    t=F(1,48)
    low=1-t+t*t/2-t**3/6
    assert low>F(97,100) and low+t**4/24<F(50,51)
    assert 43+16<F('59.4')
    assert 43*low**3+10*low**2+low**3>50
    assert 59*low**3>50
    assert F(16**2,1)/(16+F(16,15))==15
    assert F(16**2,18)>10
    assert F(16*2,18)<2
    u,v=score(F(3,8),F(3,8),F(1,4))
    assert (u,v)==(F(1,2),F(1,4))
    assert u-v==F(1,4) and v-(-1)==F(5,4)
    u,v=score(F(3,8),F(5,8),0)
    assert u-v==F(5,4)
    u,v=score(0,1,0)
    assert u-v==2
    print('PASS retention bounds, split endpoints, nominal losses and transfer corners')
