"""Conservative decision certificates for a registered roughness patch."""
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np
T=F(1,4096)


def sources(root):
    sys.path.insert(0,str(root/'penalties'))
    import codes,table
    m=codes.load_model()
    fields=[codes.patch('reference',m),codes.patch('neural',m),table.lookup_patch()]
    for a in fields:
        assert a.shape==(218,16,4) and a.dtype==np.float64
        assert np.all((a[:,:,3]>=0)&(a[:,:,3]<=1))
    return [a[:,:,3].ravel() for a in fields]


def save(v,m):
    if not m:
        return v,v,v
    center=F(round(v*m),m)
    r=F(1,2*m)
    return center,max(F(0),center-r),min(F(1),center+r)


def classify(a,b):
    x,l,u=a
    y,p,q=b
    lo=max(0,p-u,l-q)
    hi=max(q-l,u-p)
    return abs(x-y)>T, (0 if hi<=T else 1 if lo>T else -1)


def record(x,y,m,single):
    x,y=F(float(x)),F(float(y))
    a,b=save(x,0 if single else m),save(y,m)
    assert a[1]<=x<=a[2] and b[1]<=y<=b[2]
    flag,cert=classify(a,b)
    truth=abs(x-y)>T
    return (not truth,flag and not truth,truth and not flag,cert==0,cert==1,
            cert<0,cert<0 and not truth,cert>=0 and cert!=truth)


def results(root):
    ref,neural,lookup=sources(root)
    for name,values in [('neural',neural),('lookup',lookup)]:
        for m in (255,65535):
            for single in (False,True):
                rows=[record(x,y,m,single) for x,y in zip(ref,values)]
                yield name,m,single,tuple(map(sum,zip(*rows))),tuple(map(sum,zip(*rows[:16])))


if __name__=='__main__':
    for r in results(Path(__file__).resolve().parents[1]):
        print(*r)
