from lamp_cohort_fixture import saved
"""Reconstruct vertex values and subtract only the sign-change penalties."""
from lamp_cohort import HERE,render,endpoint,np
from fractions import Fraction as F
from itertools import product

def collect(seed):
    front=[]
    for t in (11,12):
        a,b=[endpoint(t,1,True,v)[3] for v in (0,1)]
        front.append(((a*b)>0,-saved()[seed,t-11]))
    (old,x),(keep,y)=front
    assert old.sum()==110 and keep.sum()==56 and not (keep&~old).any()
    def dyadic(values):
        result=[]
        for row in values:
            if row.any():
                vals=[int(q*2**90) for q in row]
                assert all(v/2**90==q for v,q in zip(vals,row,strict=True))
                result.append((vals,sum(vals)))
        return result
    return [dyadic(x[keep]),dyadic(x[old&~keep]),dyadic(y[keep])]

def margin(groups,i,j,t):
    amounts=[]
    scale=12*10**10
    moved=12*t
    for group in groups:
        total=error=0
        for v,s in group:
            # Independent expression using the two modified weights explicitly.
            w=(s-v[i]-v[j])*10**10+(10**10-moved)*v[i]+(10**10+moved)*v[j]
            total+=abs(w)
            if s==0:
                error+=abs(w)
            elif (w>0)!=(s>0):
                error+=2*abs(w)
        amounts.append((total,error))
    (before,loss),(exit_sum,_),(after,after_loss)=amounts
    rise=110*after-56*(before+exit_sum)
    fall=110*(before-after)
    return rise-110*after_loss,rise,fall-110*loss,fall

assert __debug__
cases=list(map(collect,range(201)))
archive=iter((HERE/'lamp-cohort-radius.txt').read_text().splitlines()[1:])
den=12*10**10*2**90*110*56
for t in (18127586,18127587):
    results=[[] for _ in range(4)]
    for i,j in product(range(12),repeat=2):
        if i==j and i!=0:
            continue
        for seed,g in enumerate(cases):
            for h,m in enumerate(margin(g,i,j,t)):
                results[h].append((m,seed,i+1 if i!=j else 0,j+1 if i!=j else 0))
    for k,values in enumerate(results):
        time,field,num,d,s,u,v,n=map(int,next(archive).split())
        assert (time,field)==(t,k)
        m,seed,donor,recipient=min(values)
        assert (seed,donor,recipient)==(s,u,v)
        assert F(m,den)-F(1,10**12)==F(num,d)
        assert sum(int(r[0]*10**12<=den) for r in values)==n
        assert n==int(t==18127587 and k>=2)
assert next(archive,None) is None
