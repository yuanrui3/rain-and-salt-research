"""Construct exact unit normals showing that averaging and the seven-tile vote differ."""
from fractions import Fraction as F
from math import degrees,atan2
from itertools import product
import numpy as np
from branch_loss import decompose,reversal

SIGNS = (-1,1,1,-1)
EPS = F(1,10**12)


def tilt(k):
    return F(2*k,k*k+1),F(k*k-1,k*k+1)


def loss(pred,ref):
    assert len(pred)==len(ref)==4
    for n in pred+ref:
        assert sum(x*x for x in n)==1 and n[2]>0
    e = [[p-r for p,r in zip(a,b)] for a,b in zip(pred,ref)]
    endpoint = sum(x*x for v in e for x in v)/4
    interaction = sum(sum(s*x for s,x in zip(SIGNS,axis))**2 for axis in zip(*e))
    cross = interaction-4*endpoint
    expected = np.array([endpoint,interaction,cross],float)
    got = decompose(np.array([pred],float),np.array([ref],float))
    np.testing.assert_allclose(got,expected,rtol=0.,atol=1e-16)
    return np.array([endpoint,interaction,cross],object)


def examples():
    t,w = tilt(300)
    b,z = tilt(360)
    a,h = tilt(200)
    assert max(degrees(atan2(*tilt(k))) for k in [200,300,360])<.6
    ref = [(0,s*t,w) for s in SIGNS]
    full = loss([(s*b,0,z) for s in SIGNS],ref)
    common = loss([(a,0,h)]*4,ref)
    signed = loss([(s*a,0,h) for s in SIGNS],ref)
    assert full[0]==2-2*w*z and common[0]==signed[0]==2-2*w*h>full[0]+EPS
    assert full[1]==16*(b*b+t*t) and common[1]==16*t*t and signed[1]==16*(a*a+t*t)
    assert F(1,4)<b*b/(a*a)<F(1,2)
    return full,common,signed


def exact(values,control):
    def qualifies(row):
        return row[0]-control[0]>EPS and control[1]-row[1]>EPS
    count = sum(qualifies(v) for v in values)
    pooled = sum(values)/8
    decision = (count,count>=7 and qualifies(pooled))
    assert decision==reversal(values.astype(float),np.tile(control.astype(float),(8,1)))
    return decision


def run():
    control,common,signed = examples()
    for case in (0,1):
        losses = np.empty((16,8,3),object)
        for j,k in product(range(16),range(8)):
            exceptions = (j%8,(j+1)%8) if case==0 else (j%2,)
            losses[j,k] = signed if k in exceptions else common
        by_position = [exact(row,control) for row in losses]
        assert by_position==[(6,False) if case==0 else (7,True)]*16
        by_tile = exact(sum(losses)/16,control)
        assert by_tile==((8,True) if case==0 else (6,False))
        assert all((sum(row)/8)[1]<control[1]-EPS for row in losses)
        assert (sum(sum(losses))/128)[1]<control[1]-EPS
    print('PASS exact upper-hemisphere examples, both orders, 32 positions and two averages')


if __name__=='__main__':
    run()
