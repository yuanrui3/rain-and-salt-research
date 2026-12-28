"""Sensitivity audit. Alter only the join of late scores to early sites."""
import itertools, math, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"footprint"))
import replay as f
if not __debug__:
    raise SystemExit("Enable assertions")

def rows(t,n):
    data=[]
    for order in (True,False):
        z,flag=f.replay(order,True,t,n)
        assert flag
        data.append(dict(zip(map(tuple,f.XY),zip(z,f.shade(z,z>0)))))
    out={}
    for x,y in itertools.product(range(-8,9),range(-6,7)):
        a,b=[d[x,y] for d in data]
        for (value,_),first in zip((a,b),(True,False)):
            assert value==f.scalar(x,y,first,True,t)
        if min(a[0],b[0])>0:
            out[x,y]=(abs(a[0]-b[0]),abs(a[1][3]-b[1][3]),math.dist(a[1][:3],b[1][:3]))
    return out

def label(d):
    return int(d>1e-12)-int(d< -1e-12)

def audit(early,late):
    assert len(early)==149 and len(late)==110 and late.keys()<early.keys()
    for k,line in enumerate((root/"support/results.txt").read_text().splitlines()[6:9]):
        name,*scores=line.split()
        x={i:v[k] for i,v in early.items()}
        y={i:v[k] for i,v in late.items()}
        d={i:y[i]-x[i] for i in y}
        avg=lambda seq: math.fsum(seq)/len(seq)
        a,b,c=avg(x.values()),avg(y.values()),avg([x[i] for i in y])
        counts=lambda seq: tuple(seq.count(l) for l in (1,-1,0))
        check=(a,b,b-a,c-a,avg(d.values()),0,min(d.values()),max(d.values()),*counts(list(map(label,d.values()))))
        assert all(abs(u-float(v))<=5.01e-10 for u,v in zip(check,scores,strict=True))
        changed=up=0
        for i,j in itertools.combinations(y,2):
            old=counts([label(d[i]),label(d[j])])
            new=counts([label(y[j]-x[i]),label(y[i]-x[j])])
            changed+=old!=new
            up+=new[0]>old[0]
        assert (changed,up)==[(2829,2829),(3538,3538),(3212,1480)][k]
        print(name,changed,up,'of',math.comb(len(y),2))

for n in (1,2,4,8):
    pair=(rows(8,n),rows(10,n))
    if n==1:
        base=pair
    else:
        for a,b in zip(pair,base):
            assert a.keys()==b.keys() and max(math.dist(a[i],b[i]) for i in a)<1e-12
audit(*base)
