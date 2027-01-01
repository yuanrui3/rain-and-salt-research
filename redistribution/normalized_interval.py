"""Normalize a positive total after clipping then invert each physical sign cell."""
from pathlib import Path
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from redistribution import affine,join


def corrected(x,y,hours,domain,total):
    left,right=map(F,domain)
    total=F(total)
    if left>right or total<=0:
        raise ValueError('need a positive total and a valid domain')
    hours=tuple(tuple(map(F,triple)) for triple in hours)
    cuts=sorted({left,right}|{-p/a for p,a,r in hours if a and left<-p/a<right})
    def endpoint(b):
        raw=[max(F(0),p+a*b) for p,a,r in hours]
        s=sum(raw)
        if s<=0:
            raise ValueError('a positive total cannot be restored from an empty pulse')
        return s,[total*z/s for z in raw]
    out=[]
    for lo,hi in (list(zip(cuts,cuts[1:])) or [(left,right)]):
        s,u=endpoint(lo)
        t,v=endpoint(hi)
        linear=[(m,n-m,h[2]) for h,m,n in zip(hours,u,v)]
        windows,_=affine(x,y,linear,(0,1))
        def physical(z):
            return lo+(hi-lo)*z*s/((1-z)*t+z*s)
        out.extend((physical(a),physical(b)) for a,b in windows)
    spans=join(out)
    assert len(spans)<=len(hours)+1
    return spans
