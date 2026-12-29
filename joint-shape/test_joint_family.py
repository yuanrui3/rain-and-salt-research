"""Exact identities for the synthetic family. Includes a solver cross-check. No measurements."""
from fractions import Fraction as Q
from itertools import combinations
from math import prod
assert __debug__
idx=range(5)
offset=(0,0,0,1,2)
den=[]
for m in range(2,6):
    for ids in combinations(idx,m):
        w={i:Q(1,prod(i-j for j in ids if j!=i)) for i in ids}
        assert sum(w.values())==0
        deficit=-sum(w[i]*offset[i] for i in ids)
        if deficit>0:
            den.append((ids,sum(map(abs,w.values()))/deficit,
                        sum(abs(w[i])*offset[i] for i in ids)/deficit))
assert den==[((0,2,3,4),9,7),((1,2,3,4),8,5),((0,1,2,3,4),8,3)]
basis=[[prod(i-j for j in range(k)) for i in idx] for k in idx]
q=(3,0,-6,4,-1)
def dot(x,y):
    return sum(a*b for a,b in zip(x,y))
assert [dot(q,row) for row in basis]==[0,-4,0,0,-24]
assert sum(q)==0 and dot(q,offset)==2
assert sum(map(abs,q))==14 and dot(map(abs,q),offset)==6
# Clear D. Both sides are quadratic. Check each coefficient directly.
coeff=[(0,2,7),(0,0,0),(0,1,0),(Q(1,3),Q(1,6),0),(0,0,0)]
for i in idx:
    d=offset[i]
    a=4 if i in (2,4) else 2
    assert [dot(v,[row[i] for row in basis]) for v in zip(*coeff)]==[a*d,7*d+a,7]
for p in (1,2,5):
    tau=Q(p,100)
    l,r=(1/tau-3)/8,(1/tau-3)/7
    for t,expected in [(l/2,False),(l,True),((l+r)/2,True),(r,False),(2*r,False)]:
        assert (1/(8*t+3)<=tau<1/(7*t+3))==expected
    print(p,l,r)
print('PASS all three separate denominators, polynomial identity and dual bound')

# Cross-check the published optimizer without requiring it to return our basis.
from check import verify,high_precision
from solver import optimize
x=list(map(Q,idx))
for t in (Q(1),Q(13),Q(97,8),Q(97,7),Q(47,7),Q(17,7)):
    y=[t+d for d in offset]
    r=1/(7*t+3)
    z=[v*(1+r if i in (2,4) else 1-r) for i,v in enumerate(y)]
    certificate=[w*r/2 for w in q]
    result=optimize(x,y,Q(1))
    assert result[0]==r
    for answer in (result,(r,z,certificate)):
        verify(x,y,answer,Q(1))
        high_precision(x,y,answer)
    if t==1:
        bad_dual=[Q(v,20) for v in (5,0,-6,3,-1)]
        assert dot(bad_dual,y)==r and dot(map(abs,bad_dual),y)==1
        assert sum(bad_dual)==Q(1,20)
        bad_values=z[:]
        bad_values[2]=Q(1)
        assert max(abs(v-w)/v for v,w in zip(y,bad_values))==r
        assert dot((1,-4,6,-4,1),bad_values)/24==-Q(1,40)
        for invalid in [(r,z,bad_dual),(r,bad_values,certificate)]:
            try:
                verify(x,y,invalid,Q(1))
            except AssertionError:
                continue
            raise AssertionError('infeasible witness accepted')
print('PASS six family optima and two infeasible witnesses')
