"""Rational bin bounds and independent binary32 reconstruction."""
from fractions import Fraction as F
from functools import lru_cache
from math import sqrt
import numpy as np
from drift_order_power import HERE,PLAN,sha256,quantize,predictions,decode
from test_drift_order_folds import rounded

assert __debug__ and sha256((HERE/'DriftOrderPowerPlan.md').read_bytes()).hexdigest()==PLAN


@lru_cache(None)
def component(x,m,power):
    a = F(x)*8
    if power:
        q = round(sqrt(float(abs(a)))*m)
        for side in (-1,1):
            edge = F(2*q+side,2*m)
            margin = side*(edge*abs(edge)-abs(a))
            assert margin>0 or (margin==0 and q%2==0)
        assert quantize(x,m)==(-q if x<0 else q)
        v = F(q*q,8*m*m)
        return rounded(-v if x<0 else v,'f')
    return rounded(F(round(a*m),8*m),'f')


@lru_cache(None)
def vector(u,v,m,power):
    x,y = component(u,m,power),component(v,m,power)
    t = rounded(rounded(x*x,'f')+rounded(y*y,'f'),'f')
    return tuple(map(float,(x,y,rounded(rounded(1-t,'f'),'f',True))))


def metrics(x,f):
    diff = (x[:,:,2]-x[:,:,0])-(x[:,:,3]-x[:,:,1])
    e = np.einsum('ijkl,ijkl->ij',diff,diff)/16
    a,b = np.sqrt(e.mean(axis=1))
    label = 'H' if b-a>1e-9 else 'L' if a-b>1e-9 else 'T'
    return label,f[:2]==['L','H'] and label=='H',np.sqrt(e)


for m in [127,511,2047,32767]:
    for sign in [-1,1]:
        for v in [0.,.03125,.125]:
            component(sign*v,m,True)
for point in [[0,0,0],[0,0,-1],[.126,0,1],[float('nan'),0,1]]:
    try:
        decode(np.array([point],float),8)
    except ValueError:
        continue
    raise AssertionError(point)
rows = (HERE/'drift-order-power.txt').read_text().splitlines()
archive = (HERE/'drift-order-fixed.txt').read_text().splitlines()
assert len(rows)==265
for k,x,f in predictions():
    base,joint,ref = metrics(x,f)
    zero = ref<=1e-12
    cells,idx = np.unique(x.reshape(-1,3),axis=0,return_inverse=True)
    for i,b in enumerate([8,10,12,16]):
        for power in [False,True]:
            row = rows[1+8*k+2*i+power].split()
            assert row[:3]==[str(k),str(b),'power' if power else 'linear']
            table = np.array([vector(float(u),float(v),2**(b-1)-1,power) for u,v,z in cells])
            oracle = table[idx.ravel()].reshape(x.shape)
            if power:
                assert np.array_equal(oracle,decode(x,b))
            label,j,d = metrics(oracle,f)
            lost = (d<=1e-12)&~zero
            new = (d>1e-12)&zero
            if not power:
                old = lost
                prev = archive[5+8*k+i].split()
                assert prev[8:10]==[label,str(int(j))]
                assert list(map(int,prev[13:]))==[*lost.sum(axis=1),*new.sum(axis=1)]
            assert list(map(int,row[3:9]))==[label!=base,j!=joint,lost.sum(),new.sum(),
                                            (old & ~lost).sum(),(lost & ~old).sum()]
            err = np.sqrt(((table-cells)**2).sum(axis=1)).max()
            np.testing.assert_allclose(list(map(float,row[9:])),[err,abs(d-ref).max()],rtol=0,atol=1e-15)
assert k==32
