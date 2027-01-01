"""Independent exact split integration vs. the scalar cone, no numerical solver."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from intake_cone_hand import accepts


def integrate(a,b,h):
    # Split at 10 mm/h, integrate both admitted and spilled water separately.
    ts=[F(0),F(1)]
    if a!=b:
        root=F(10-a,b-a)
        if 0<root<1:
            ts.insert(1,root)
    water=spill=F(0)
    for l,r in zip(ts,ts[1:]):
        x,y=(a+(b-a)*z for z in (l,r))
        dt=(r-l)*h
        water+=dt*(min(10,x)+min(10,y))/2
        spill+=dt*(max(0,x-10)+max(0,y-10))/2
    assert water+spill==h*(a+b)/2
    return spill


def check():
    grid=(0,F(1,1000),F(16,5),F('9.999'),10,F('10.001'),F('25.6'),28,32)
    count=0
    for a,b,h in product(grid,grid,(F(1,3600),F(1,2),F(1))):
        u,v=h*(a-10),h*(b-10)
        exact=integrate(a,b,h)
        for s in (F(1,13),F(1),F(961)):
            for candidate in (0,(u+v)/2,u/2,v/2,exact,exact-F(1,10**14),exact+F(1,10**14)):
                assert accepts(s*u,s*v,s*candidate)==(candidate>=exact),(a,b,h,s,candidate)
                count+=1
    print('PASS',count,'exact cone membership checks against split integration')


if __name__=='__main__':
    assert __debug__
    check()
