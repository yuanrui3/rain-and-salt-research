"""Near equality under reflected updates, checked without any storm data."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import numpy as np

from test_reflection import simulate
from test_identity import frost

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'transition'))
import cell
sys.path.insert(0,str(ROOT/'shelter'))
from check import packed

ZERO = F(0)
Q = F(17,20)
L = F(15,16)
X,Y = F(8,60),F(24,60)
C,B,D,K = F(5243,8500),F(1157*144,418600),F(4,5),F(23,100)
LEFT,RIGHT = F(16,100),F(17,100)


def constants(x,y,b,d,k):
    if not (0<x<y and b>0 and 0<=d<=1 and 0<=k*x<1):
        raise ValueError('invalid reflected update')
    u,v = k*x,min(F(1),k*y)
    w = v+u*(1-v)
    j = d*(v+(1+b*x)*w)/(b*x)
    m = d*(v*(1+b*y)+u*(1+b*x))/(b*(y-x))
    return Q*L*max(1,j,m),3*Q/(1-u)


def code(f):
    return (255*f+F(1,2))//1


def analytic(h):
    if not C*X<h<C*Y:
        raise ValueError('outside first cooling interval')
    u,v = K*X,K*Y
    p = C*Y-(h-C*X)/(1+B*X)
    q = C*(X+Y)-h
    assert 0<q<p<F(8,5)
    values = []
    for thickness,rime,order in ((p,D*v,(X,Y)),(q,D*(v+u*(1-v)),(Y,X))):
        f = frost(thickness,rime)
        assert (-thickness,thickness,rime,f)==simulate(h,ZERO,-C,B,D,K,order)
        values.append((thickness,rime,f,code(f)))
    return tuple(values)


def between(depth):
    if type(depth)!=int or depth<0:
        raise ValueError('bad depth')
    a,b = LEFT,RIGHT
    for _ in range(depth):
        mid = (a+b)/2
        if 510*analytic(mid)[0][2]>=1:
            a = mid
        else:
            b = mid
    return a,b


def drift(left,right):
    return tuple((u-v)-(p-q) for (u,v),(p,q) in
                 zip(zip(*left,strict=True),zip(*right,strict=True),strict=True))


def floating_check(pair):
    # Independent implementation in the released vector solver. Do not
    # use binary64 to decide signs in arbitrarily small brackets.
    contrasts = []
    for i,minutes in enumerate(((8,24),(24,8))):
        state = np.column_stack([np.array(pair,float),np.zeros(2)])
        for t in minutes:
            weather = np.array([[0,.5,60*t,-3,1,0,0,0,0,80,0]]*2,float)
            np.testing.assert_allclose(np.array(cell.rates(weather)).T,
                                       np.array([[-C,B,D,K]]*2,float),atol=1e-14,rtol=0)
            state = cell.advance(state,weather,3600)
        expected = [analytic(h)[i] for h in pair]
        np.testing.assert_allclose(state,np.array([[-p,r] for p,r,_,_ in expected],float),
                                   atol=1e-14,rtol=0)
        np.testing.assert_array_equal(packed(state)[:,2],[row[3] for row in expected])
        raw = .85*state[:,1]*cell.smooth(-state[:,0]/1.6)
        coded = packed(state)[:,2].astype(int)
        contrasts.append((raw[0]-raw[1],coded[0]-coded[1]))
    assert contrasts[0][0]<contrasts[1][0]
    assert contrasts[0][1]-contrasts[1][1]==1


def certificate():
    assert 510*analytic(LEFT)[0][2]>1>510*analytic(RIGHT)[0][2]
    assert 510*analytic(LEFT)[1][2]<3 and 510*analytic(RIGHT)[1][2]>1
    for m in range(2):
        assert analytic(LEFT)[m][2]>analytic(RIGHT)[m][2]
        assert 510*analytic(LEFT)[m][2]<3
    cp,cr = constants(X,Y,B,D,K)
    for depth in (0,4,12,20,40,80,160):
        a,b = between(depth)
        assert b-a==F(1,100*2**depth)
        if depth<=20:
            floating_check((a,b))
        for direction,h,g in ((1,a,b),(-1,b,a)):
            z = drift(analytic(h),analytic(g))
            assert z[0]==(h-g)*B*X/(1+B*X)
            assert z[1]==0 and z[3]==direction
            assert abs(z[2])<=cp*abs(z[0])+cr*abs(z[1])
            assert drift(analytic(g),analytic(g))==(0,0,0,0)
        yield depth,a,b,drift(analytic(a),analytic(b))
