"""Independent direct sums on the plane, sharing only the fitted material."""
from pathlib import Path
from math import dist, fsum
from fractions import Fraction as Q
import sys
import numpy as np
from reader_outside import rows, excluded

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'materials'))
from ice import evaluate,load_model

def direct(t,net):
    # Traverse rows first, unlike the two archive writers.
    sites=[(x,y) for y in range(-6,7) for x in range(-8,9)]
    uv=np.array([((2*x+17)/34,(2*y+13)/26) for x,y in sites])
    def branch(stamp_time):
        values=[]
        for x,y in sites:
            amount=4 if y>=0 else 0
            for tick in (3,7):
                if tick==stamp_time:
                    if 4*x*x+9*y*y<=144:
                        amount+=8
                elif x<=0:
                    amount//=2
            values.append(max(0,amount-(t-8))/16)
        h=np.array(values)
        return h,evaluate(uv,h,100,h>0,net)
    a,p=branch(7)
    b,q=branch(3)
    out=(a>0)^(b>0)
    assert not ((b>0)&(a==0)).any()
    assert {s for s,v in zip(sites,out) if v}=={
        (x,y) for x,y in sites if t>=12 and x<=0 and y<0 and 4*x*x+9*y*y<=144}
    assert int(out.sum())==(0 if t==10 else 17)
    assert np.array_equal(p[a==b],q[a==b])
    fields={'film':abs(a-b),'rough':abs(p[:,3]-q[:,3]),
            'normal':[dist(v[:3],w[:3]) for v,w in zip(p,q,strict=True)]}
    for name,values in fields.items():
        selected=[v for v,keep in zip(values,out,strict=True) if keep]
        yield name,Q(fsum(selected))/Q(fsum(values))

if not __debug__:
    raise SystemExit("Enable assertions")
assert excluded((0,0),(0,0),0) is None
assert excluded((Q(4),Q(5)),(Q(3),Q(4)),1)==(0,Q(2,5))
for malformed in [((1,2),(3,4),1),((3,4),(1,2),0)]:
    try:
        excluded(*malformed)
    except ValueError:
        continue
    raise AssertionError("inconsistent totals accepted")
net=load_model()
archived={(int(t),k):(a,b) for t,k,a,b in rows(ROOT)}
assert len(archived)==9
for t in (10,12,13):
    observed=dict(direct(t,net))
    for k,v in observed.items():
        lo,hi=archived[t,k]
        assert lo<=v<=hi,(t,k,float(lo),float(v),float(hi))
    if t>10:
        assert observed['rough']<observed['film']<observed['normal']
print('PASS direct exclusive sums for all nine channel and time combinations')
