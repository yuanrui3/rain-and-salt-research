"""Fraction identities for the rescaled pulse. No model or trajectory loop."""
from fractions import Fraction as F


def invert(t,left,right):
    return t*left/((1-t)*right+t*left)


def case(e):
    assert 0<e<=1
    d=15+e
    edge=2*e
    s0,s1=d,d+edge
    late=d*edge/s1
    center=d*d/s1
    assert center+late==d and 10<center<15 and 0<late<10
    # Linear rain interpolation from b=0 to b=2e reaches the event at
    # t (where center depth is exactly 15). Invert it back to gauge units.
    t=(d-15)/(d-center)
    endpoint=edge*invert(t,s0,s1)
    assert edge*invert(1-t,s1,s0)==edge-endpoint
    assert endpoint==d*e/15 and 0<endpoint<edge
    assert d*d/(d+endpoint)==15 and d*endpoint/(d+endpoint)==e
    assert d*d/(d+endpoint/2)>15
    r=F(50,51)
    assert 43+d<F('59.4') and 43*r**3+10*r*r>50
    print('excess',e,'cutoff',endpoint,'outer remaining pulse',late)


if __name__=='__main__':
    assert __debug__
    case(F(1))
    case(F(1,1000))
