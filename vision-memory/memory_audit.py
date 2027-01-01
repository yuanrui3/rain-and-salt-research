"""Post-table check using exact sums. Synthetic observations only."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from memory_control import RULES, assess, point


def polynomial(p):
    return 1431*p*p-686*p+58


def check():
    weights = RULES['recent']
    for mask in range(16):
        a,b,c,d = [(mask>>i)&1 for i in range(4)]
        voted = 2*(8*a+12*b+18*c+27*d)>=65
        assert voted==bool((d and a+b+c) or a*b*c)
    for j in range(33):
        p = F(j,64)
        # Average over the two balanced current labels, both possible observed bits.
        combos = [(y,x,(1-p if y==x else p)/2,p if x==0 else 1-p)
                  for y in (0,1) for x in (0,1)]
        current = sum(prob*(q-y)**2 for y,x,prob,q in combos)
        positive = sum(2*prob for y,x,prob,q in combos if not y and 2*q>=1)
        b,m,f = assess('event','recent',p)
        assert current==p*(1-p) and b-current==polynomial(p)/975
        first = point((1,1,1,0),0,weights,p)[1]
        second = point((1,0,0,0),0,weights,p)[1]
        assert first==p+(1-p)**4-p**4 and second==p
        assert f==(first+second)/2
        if j<32:
            assert f-positive==((1-p)**4-p**4)/2>0
        else:
            assert positive==1 and f==F(1,2)
        if j==16:
            print('p=1/4',current,b,b-current,first,second,f,positive,m)
    roots = [(i,i+1) for i in range(5000) if
             polynomial(F(i,10000))*polynomial(F(i+1,10000))<0]
    assert len(roots)==2
    print('PASS 16 votes, 33 noise levels, brackets in ten-thousandths',roots)


if __name__=='__main__':
    assert __debug__
    check()
