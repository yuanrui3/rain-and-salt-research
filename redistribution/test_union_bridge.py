"""Bridge normalized hydrology to the shared decision test. All inputs invented."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_pulse_union import verify
from normalized_interval import corrected

W=(F(3,8),F(3,8),F(1,4))
R=F(50,51)


def bridge():
    domain=(-2,2)
    back=(589,590)
    split=((0,-1,R),(16,0,R),(0,1,R))
    yes=((8,0,R),(8,0,R),(0,0,R))
    no=((0,0,R),(16,0,R),(0,0,R))
    menu=((split,split,no),(yes,no,yes))
    rows=tuple(tuple(corrected(43,0,m,domain,16) for m in route) for route in menu)
    k=F(16,15)
    both=((-2,-k),(k,2))
    all_b=(domain,)
    assert rows==((both,both,()),(all_b,(),all_b))
    hull=tuple(tuple(((p[0][0],p[-1][1]),) if p else () for p in row) for row in rows)
    assert verify(W,hull,domain,back,0)[:3]==(1,True,0)
    for i in range(9):
        eta=F(i,8)
        actual=verify(W,rows,domain,back,eta)
        gain=min(F(1,4)+4*eta,F(3,4)+2*eta,F(2))
        assert actual[:3]==(2,False,gain)
        assert actual[3][1][0]==gain
        assert actual[3][0][0]==min(F(1),2*eta-F(1,4))


def coordinate():
    # Shift physical lambda by minus one half so issue is the midpoint.
    domain=(F(-1,2),F(1,2))
    def case(s):
        return corrected(42,5,((14,12*s,R),(1,-2*s,R)),domain,10)
    good=corrected(42,5,((8,0,R),(2,0,R)),domain,10)
    a,b=case(1),case(-1)
    assert a==((domain[0],F(-1,6)),) and b==((F(1,6),domain[1]),)
    assert good==(domain,)
    physical=((a,b,good),((),(),()))
    wrong=((((domain[0],0),),((0,domain[1]),),good),((),(),()))
    assert verify(W,physical,domain,(590,600),0)[:3]==(0,False,F(1,4))
    assert verify(W,wrong,domain,(590,600),0)[:3]==(1,True,0)


if __name__=='__main__':
    assert __debug__
    bridge()
    coordinate()
    print("PASS fixed-total hull, nine radii and physical vs normalized midpoint")
