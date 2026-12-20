"""Tests on invented polynomial fields before assessing the stamp."""
from fractions import Fraction as F
from strips import N, Z, U, search, direction, bracket, witness, certify, strict


def run():
    # Repeated root, endpoint equality and an increasing target-width slope.
    touch = (F(1,4),-U,U)
    assert search([touch],Z,U)==F(1,2)
    assert search([touch],Z,U,True) is None
    assert not strict(touch,Z,U)
    assert search([(Z,U)],Z,U)==0
    assert search([(U,-U)],Z,U,True) is None
    g = ((F(1,4),U),(-U,))
    h = ((F(1,4),-U),(U,))
    assert direction(g)==-1 and direction(h)==1
    assert bracket([g],1)[:2]==(N//4-1,N//4)
    assert bracket([g],1,True)[:2]==(N//4,N//4+1)
    assert bracket([h],-1)[:2]==(N//4-1,N//4)
    mixed = ((U,),(-U,U),(U,))
    assert direction(mixed)==0
    try:
        bracket([g,h],1,True)
    except ArithmeticError:
        pass
    else:
        raise AssertionError('incompatible slopes')
    # Along q=1 the first can win only below 1/2 and the second only above.
    left = ((F(1,2),U),(-U,))
    right = ((F(3,2),-U),(-U,))
    assert witness([left],U,1,True) and witness([right],U,1,True)
    assert witness([left,right],U,1,True) is None
    assert certify(((F(5,16),-U,U),),1)
    assert not certify((touch,),1)
    print('PASS repeated and endpoint ties, mixed slopes, disjoint wins and width grid')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
