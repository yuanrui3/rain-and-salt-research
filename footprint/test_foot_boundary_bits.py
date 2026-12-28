"""Independent exact code and endpoint checks, including equal films."""
from fractions import Fraction as F
from io import StringIO
from contextlib import redirect_stdout
from test_foot_boundary import oracle,evaluate,NET,HERE
from foot_boundary_bits import study,code,main

assert __debug__
for k in range(8):
    assert code((2*k+1,16),8)==(k+k%2,1)
assert code((1,2),255)==(128,1) and code((1,2),253)==(126,1)

def frame(t,seed):
    xy=[(x,y) for y in range(6,-7,-1) for x in range(8,-9,-1)]
    uv=[[(x+8.5)/17,(y+6.5)/13] for x,y in xy]
    doses=[[oracle(x,y,t,True,i)/32 for x,y in xy] for i in (0,1)]
    p,q=[evaluate(uv,d,seed,[z>0 for z in d],NET)[:,3] for d in doses]
    return {pt:(F(float(u)),F(float(v))) for pt,u,v,a,b in zip(xy,p,q,*doses,strict=True) if a*b>0}

def means(a,b):
    return sum(b.values())/56-sum(a.values())/110,sum(b[k]-a[k] for k in b)/56

def contrast(f,L):
    result={}
    for k,(x,y) in f.items():
        if L:
            assert (x*L).denominator!=2 and (y*L).denominator!=2
            result[k]=abs(round(x*L)-round(y*L))
        else:
            result[k]=abs(x-y)
    return result

with redirect_stdout(StringIO()) as log:
    main()
assert log.getvalue()==(HERE/'foot-boundary-bits.txt').read_text()
archive={b:rows for b,rows,ties in study() if not ties}
assert sorted(archive)==list(range(4,17))
obs_limit=F(41,110)+F(24,56)
fixed_limit=F(48,56)
margins=[]
for seed in range(201):
    a,b=[frame(t,seed) for t in (11,12)]
    x,y=contrast(a,None),contrast(b,None)
    assert len(a)==110 and len(b)==56 and b.keys()<a.keys()
    observed,fixed=means(x,y)
    assert observed>0>fixed
    margins.append((observed,-fixed))
    up=sum(y[k]-x[k]>F(1,10**12) for k in y)
    for bits,rows in archive.items():
        L=2**bits-1
        early,late=contrast(a,L),contrast(b,L)
        obs=110*sum(late.values())-56*sum(early.values())
        delta=sum(late[k]-early[k] for k in late)
        count=sum(late[k]>early[k] for k in late)
        assert rows[seed]==(obs,delta,count,up)
        assert abs(F(obs,56*110*L)-observed)<=obs_limit/L
        assert abs(F(delta,56*L)-fixed)<=fixed_limit/L

for limit,margin in zip((obs_limit,fixed_limit),map(min,zip(*margins)),strict=True):
    print('bound',float(margin),next(b for b in range(1,32) if limit/(2**b-1)<margin))
for label,condition in [('observed',lambda a,b,c,d:a>0),('within',lambda a,b,c,d:b<0),
                        ('reversal',lambda a,b,c,d:a>0>b),('any_up',lambda a,b,c,d:bool(c)==bool(d))]:
    good=[k for k in archive if all(condition(*r) for r in archive[k])]
    print(label,next((k for k in good if set(range(k,17))<=set(good)),None))
