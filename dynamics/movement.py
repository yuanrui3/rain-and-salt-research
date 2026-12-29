"""Exploratory bounds on displacement from published, rounded MAEs."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from itertools import product
p=Path(__file__).resolve().parent/'results.txt'
assert __debug__ and sha256(p.read_bytes()).hexdigest()=='f2da970faee6f6f4f4957932213129e78c46544532c78a57d4d54c082d4bfdc6'
summary={}
for line in p.read_text().splitlines():
    fields=line.split()
    if ' vs ' in line:
        g,_,ref=fields[:3]
        assert '128 pairs' in line
    if fields and fields[0] in ('fine','coarse','stream'):
        summary[g,ref,fields[0]]=F(fields[3])
def fraction(d,a,b):
    # d = E|r2-r10|; a,b are mean distances from r10,r2 to the predictor.
    if d<=0 or abs(a-b)>d or a+b<d:raise ValueError('inconsistent means')
    return (d+a-b)/(2*d)
# Independent checks by clipping each segment before crossing the prediction.
for x,u,v in product((-1,0,1),repeat=3):
    if u==v:continue
    toward=max(0,min(1,F(x-u,v-u)))
    assert fraction(abs(u-v),abs(x-u),abs(x-v))==toward
for group in ('test','longer'):
    d=summary[group,'finer','fine']
    for model in ('coarse','stream'):
        a,b=(summary[group,ref,model] for ref in ('fine','finer'))
        e=F(1,200000)
        assert a-e+b-e>d+e and d>e and abs(b-a)>2*e
        # For fixed d the ratio decreases with b-a. For fixed b-a
        # it is monotone in d. Intersect with [0,1] for triangle inequalities.
        raw=[(1-(b-a+s*2*e)/(d+t*e))/2 for s,t in product((-1,1),repeat=2)]
        lo=max(F(0),min(raw))
        hi=min(F(1),max(raw))
        assert lo<=hi
        print(group,model,'toward',lo,hi,'percent',float(100*lo),float(100*hi))
