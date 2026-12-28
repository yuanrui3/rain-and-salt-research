from lamp_cohort_fixture import saved
"""Verify all vertices directly at the archived fraction, without interpolation."""
from fractions import Fraction as F
from itertools import permutations
from contextlib import redirect_stdout
from io import StringIO
from lamp_cohort_exact import HERE,main,crossing
from lamp_cohort import endpoint,render,np

assert __debug__
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'lamp-cohort-exact.txt').read_text()
lines=buf.getvalue().splitlines()
radius=F(lines[2].split()[1])
assert F(18127586,10**10)<radius<F(18127587,10**10)
assert lines[1].split()[1:]==['48','0','0','0','1'] and lines[3]=='actual_margin 0'

# 1/4 - |t-1/4| + 1/8 has positive left and negative right endpoint.
# Its endpoint chord reaches zero before the function does.
def kink(t):
    return F(3,8)-abs(t-F(1,4))
assert kink(crossing(F(0),F(1),kink(0),kink(1)))>0 and kink(F(5,8))==0

den=12*radius.denominator
move=12*radius.numerator
unit=2**90
total=den*unit*56*110
zeros=[[],[],[],[]]
negative=[0]*4
for seed in range(201):
    groups=[]
    for t in (11,12):
        a,b=[endpoint(t,2,True,v)[3] for v in (0,1)]
        old=(a*b)>0
        difference=-saved()[seed,t-11]
        groups.append((old,difference))
    (s,x),(k,y)=groups
    sites=[]
    for group,values in enumerate([x[s&~k],x[k],y[k]]):
        for row in values:
            if row.any():
                v=[int(q*unit) for q in row]
                assert all(w/unit==q for w,q in zip(v,row,strict=True))
                sites.append((group,v,sum(v)))
    for i,j in [(0,0),*permutations(range(12),2)]:
        amount=[0]*3
        loss=[0]*3
        for g,v,signed in sites:
            result=(signed-v[i]-v[j])*radius.denominator
            result+=v[j]*(radius.denominator+move)+v[i]*(radius.denominator-move)
            amount[g]+=abs(result)
            if signed*result<0:
                loss[g]+=2*abs(result)
            elif signed==0:
                loss[g]+=abs(result)
        actual_up=110*amount[2]-56*(amount[0]+amount[1])
        actual_down=110*(amount[1]-amount[2])
        for h,q in enumerate([actual_up-110*loss[2],actual_up,actual_down-110*loss[1],actual_down]):
            margin=q*10**12-total
            if i==j:
                assert margin>0
            negative[h]+=margin<0
            if margin==0:
                zeros[h].append((seed,i+1,j+1))
assert negative==[0]*4
assert zeros==[[],[],[(83,7,5)],[(83,7,5)]]
