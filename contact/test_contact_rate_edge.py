"""Boundary witnesses and independent strict feasibility by edge relaxation."""
from hashlib import sha256
from fractions import Fraction as F
from contact_slew import ROOT,records

PLAN = 'b898b94fdb96e0d20754bdb1fac2f85eb4d9677748cde86379932b38a73e5315'
assert __debug__ and sha256((ROOT/'ContactRateEdgePlan.md').read_bytes()).hexdigest()==PLAN
y = [row[0] for row in records()['return'][1]['signed']]
assert y==[0,0,80,80,80,0,0,0,0,80,0,0,0]


def feasible(k,r,role):
    # Orientation: potential(t) is negative response, potential(t+13) bias.
    edges = []
    ref = 26
    def constrain(i,j,bound,strict=False):
        # Any simple cycle has at most 27 edges. A positive scaled
        # integer cycle stays positive after the strict-edge adjustments.
        edges.append((i,j,bound*28-int(strict)))
    def cap(i,j,width):
        constrain(i,j,width)
        constrain(j,i,width)
    for t,a in enumerate(y):
        cap(ref,t+13,1000*(20-2*r))
        constrain(t,t+13,(a+2*r)*1000)
        constrain(t+13,t,(2*r-a)*1000)
        if t<=1:
            cap(ref,t,0)
        if t:
            cap(t+12,t+13,1000)
        if t>=5:
            cap(t-1,t,k)
        if t>=10 and role is None:
            cap(ref,t,10000)
    if role is not None:
        t,sign = role
        if sign==1:
            constrain(ref,t,-10000,True)
        else:
            constrain(t,ref,-10000,True)
    value = [0]*27
    for _ in range(27):
        previous = value.copy()
        for a,b,w in edges:
            value[b] = min(value[b],previous[a]+w)
        if previous==value:
            return True
    return False


def witness(k,r,x,b,censored):
    assert x[:2]==[0,0]
    assert all(abs(a-u-v)<=2*r and abs(v)<=20-2*r for a,u,v in zip(y,x,b,strict=True))
    assert max(abs(v-u) for u,v in zip(b,b[1:]))<=1
    assert max(abs(v-u) for u,v in zip(x[4:],x[5:]))<=k
    assert x[9]>10 and (max(map(abs,x[10:]))>10)==censored


for t in [20,10]:
    witness(60-t,10,[0,0,80,80,60,t,t,t,t,60,t,t,t],[0]*13,t==20)
b = [int(i in (4,9)) for i in range(13)]
witness(79,0,[a-z for a,z in zip(y,b)],b,False)
for delta in [F(1),F(1,1000),F(1,10**12)]:
    b = [0]+[1-i if i<=8 else 2-i-delta for i in range(1,13)]
    witness(80+delta,0,[a-z for a,z in zip(y,b)],b,True)
for r,edges in [(10,[40,50]),(0,[79,80])]:
    for edge in edges:
        for d in [-1,0,1]:
            k = edge*1000+d
            bracket = feasible(k,r,None)
            censored = any(feasible(k,r,(t,sign)) for t in [10,11,12] for sign in [-1,1])
            assert bracket==(k>=(50000 if r else 79000))
            assert censored==(k>=40000 if r else k>80000)
            print(r,k,bracket,censored)
