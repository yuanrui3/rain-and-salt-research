"""Closed-form checks on the stated rational examples. No time stepping."""
from fractions import Fraction as F

r=F(50,51)
C=F('59.4')


if __name__=='__main__':
    assert __debug__
    # Stock 42, split ten between two hours, second depth b.
    assert 42+10<C
    assert (50-52*r*r)/(r-r*r)==1
    assert 52*r*r-50==F(-50,2601) and r-r*r==F(50,2601)
    # Stock 36, equal ten pulses, previous runoff five.
    assert 36+20<C and 46*r*r+10*r>50
    # Stock 42, clipped (-b,2,b). Largest entering sum cannot hit the cap.
    common=42*r**3+2*r**2
    early=(50-common)/r**3
    late=(50-common)/r
    assert 42+2+10<C and 0<late<early<10
    assert common+early*r**3==common+late*r==50
    assert common+9*r**3<50<common+9*r
    assert early==F(50,1)/r**3-42-2/r
    assert late==50/r-42*r**2-2*r
    print('fixed-total cutoff',1,'singleton',0)
    print('clipped endpoints',-early,late,'center excess',common)
    print('PASS affine margins, exact singleton and separated success intervals')
