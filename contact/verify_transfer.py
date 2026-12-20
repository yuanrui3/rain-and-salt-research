"""Independent formula checks for the approximate shader experiment."""
from fractions import Fraction as Q
from functools import lru_cache
from math import sqrt
from pathlib import Path
import numpy as np

import transfer as run
import verify_continuation as truth
from enclose import S
import reference as ref

HERE = Path(__file__).resolve().parent
N = len(ref.POINTS)
OUTSIDE = [not ref.inside(*p) for p in ref.POINTS]
UV = np.array([((2*x+17)/34,(2*y+13)/26) for x,y in ref.POINTS])
EPS = 1e-10


def same(a,b):
    np.testing.assert_allclose(a,b,atol=EPS,rtol=0)


def signals(z):
    angles = np.array([ref.tau*(a*UV[:,0]+b*UV[:,1])+phase
                       for (a,b,_),phase in zip(ref.WAVES,ref.PHASE,strict=True)]).T
    return np.column_stack((np.sin(angles),np.cos(angles),2*z-1))


def correction(x,method):
    if method == 'neural':
        net = run.compare.f.NET
        for i in (1,2,3):
            x = np.einsum('ij,jk->ik',x,net[f'w{i}'])+net[f'b{i}']
            if i < 3:
                x = np.tanh(x)
        return x
    assert method == 'table'
    direction,weights = run.table()
    # Evaluate the complete basis, without the renderer's two-knot indexing.
    knots = np.arange(24)
    pos = np.clip((np.sum(x*direction,axis=1)+1)*11.5,0,23)
    hats = np.maximum(0,1-abs(pos[:,None]-knots))
    same(hats.sum(axis=1),1.)
    linear = np.column_stack((x,np.ones(len(x))))
    pairs = np.array([x[:,j]*x[:,k] for j in range(9) for k in range(j,9)]).T
    affine = (hats[:,:,None]*linear[:,None,:]).reshape(len(x),-1)
    return np.column_stack((linear,pairs,affine))@weights


@lru_cache(1024)
def independent(method,event,t):
    mats = []
    for s in (0,1):
        z = np.array([truth.level(x,y,t,s,event) for x,y in ref.POINTS])
        proposed = run.films(event,t)[s]
        same(z,proposed)
        assert np.array_equal(z>0,proposed>0)
        g = correction(signals(z),method)
        slope = .14*z[:,None]*np.clip(g[:,:2],-1.5,1.5)
        normal = np.column_stack((slope,np.ones(N)))
        normal /= np.sqrt(1+np.sum(slope**2,axis=1))[:,None]
        same(np.linalg.norm(normal,axis=1),1)
        assert np.all(normal[z==0] == [0,0,1])
        mats.append(normal)
    delta = mats[1]-mats[0]
    assert np.all(delta[OUTSIDE]==0)
    if event == 'Clear':
        assert not delta.any()
    same(run.fitted(method,event,t),delta.ravel())
    return delta.ravel()


def norm(x):
    return np.linalg.norm(x)/sqrt(N)


def centre(box):
    return (box.lo+box.hi)/(2*S)


@lru_cache(1024)
def analytic(event,t):
    target = np.array(truth.oracle(event,t)[0])
    same(target,[centre(b) for b in run.target(event,t)])
    return target


def project(event,a,b,p):
    # Remove the common factors of two in the exact midpoint calculation.
    if a == b:
        return 0,0,0
    terms = []
    for x,y,z in zip(run.target(event,a),run.target(event,b),p,strict=True):
        q = Q(float(z))*S
        lo,hi = q.numerator//q.denominator,-((-q.numerator)//q.denominator)
        terms.append(((2*lo-x.hi-y.hi)//2,-((x.lo+y.lo-2*hi)//2)))
    active = [v for i,v in enumerate(terms) if ref.POINTS[i//3][1] >= 0
              and ref.inside(*ref.POINTS[i//3])]
    ids = [i for i in range(16) if i+1 > 16*a and i < 16*b]
    bounds = []
    for i in ids:
        derivative = run.material.field(event,Q(i,16),Q(i+1,16),True)
        low = high = 0
        for (x,y),d in zip(active,derivative,strict=True):
            low += min(x*(d.lo if x>=0 else d.hi),y*(d.lo if y>=0 else d.hi))
            high += max(x*(d.hi if x>=0 else d.lo),y*(d.hi if y>=0 else d.lo))
        bounds.append((low,high))
    table = run.study.pieces(event)[1]
    k = min(v for (i,j),v in table.items() if i in ids and j in ids)
    return k,min(x for x,y in bounds),max(y for x,y in bounds)


def label(x,y):
    lower,upper = Q(x[0]-y[1],S),Q(x[1]-y[0],S)
    tol = Q(1,10**9)
    if lower > tol:
        return 'loss'
    if upper < -tol:
        return 'win'
    return 'tie' if -tol <= lower and upper <= tol else 'unresolved'


def has_interior(parts):
    a,b = parts[0][0],parts[-1][1]
    return any(x<y or a<x<b for x,y in parts)


def check_error(event,parts,p,alt,data):
    a,b = parts[0][0],parts[-1][1]
    left,right = analytic(event,a),analytic(event,b)
    offset = alt-(left+right)/2
    gap = norm(left-right)/2
    h = max(norm(alt-left),norm(alt-right))
    same(h,sqrt(gap**2+norm(offset)**2+abs(offset@(right-left))/N))
    lo,hi,exact,d,e = data
    assert 0 <= lo <= hi and 0 <= d <= e
    same(lo/S,h)
    same([d/S,e/S],np.full(2,norm(offset)))
    k,l,u = project(event,a,b,p)
    v = [run.box(float(value))-(x+y)/2 for value,x,y in
         zip(p,run.target(event,a),run.target(event,b),strict=True)]
    assert run.projection(event,a,b,v) == (k,l,u)
    assert k >= 0
    cap = Q(0)
    # Three isolated points still have a feasible interior history.
    more = has_interior(parts)
    if l < 0 < u and more:
        cap = max(0,(b-a)*(u-l)/2-(b-a)**2*k/4)
    assert exact == int(cap==0)
    same(hi/S,sqrt(h*h+float(cap/(N*S*S))))
    for t in truth.GRID:
        if any(x<=t<=y for x,y in parts):
            assert norm(alt-analytic(event,t)) <= hi/S+EPS


@lru_cache(2048)
def audit(method,event,parts,record):
    a,b = parts[0][0],parts[-1][1]
    mid = (a+b)/2
    t = mid if any(l<=mid<=r for l,r in parts) else min(
        (q for pair in parts for q in pair),key=lambda q:(abs(q-mid),q))
    independent_two = (independent(method,event,a)+independent(method,event,b))/2
    independent_one = independent(method,event,t)
    two,one = run.predictions(method,event,parts)
    same(two,independent_two)
    same(one,independent_one)
    radius = norm(analytic(event,a)-analytic(event,b))/2
    same([x/S for x in record[:2]],np.full(2,radius))
    x,y = record[2:7],record[7:12]
    check_error(event,parts,two,independent_two,x)
    check_error(event,parts,one,independent_one,y)
    assert label(x,y) == record[-1]
    if a==b or event=='Clear':
        assert np.array_equal(two,one) and x==y and record[-1]=='tie'


def verify(lines):
    archive = {}
    for raw in (HERE/'admissible.txt').read_text().splitlines():
        _,e,x,m,s,*_ = raw.split()
        archive[e,x,m] = tuple(tuple(map(Q,p.split(':'))) for p in s.split(','))
    assert len(archive)==260
    remaining = {(method,event,key) for method in ('neural','table')
                 for event in truth.LOSSES for key in archive}
    for row in lines:
        method,event,e,x,m,*values,decision = row.split()
        assert len(values)==12
        key = e,x,m
        remaining.remove((method,event,key))
        # Exact discrete decisions and analytic bounds. Fitted outputs may
        # differ slightly across numerical libraries. Audit local and stored.
        saved = (*map(int,values),decision)
        fresh = run.result(method,event,archive[key])
        for j,(x,y) in enumerate(zip(saved,fresh,strict=True)):
            if j in (0,1,4,9,12):
                assert x == y
            else:
                assert abs(x-y)*10**10 <= S
        for record in (saved,fresh):
            audit(method,event,archive[key],record)
    assert not remaining


if __name__ == '__main__':
    verify((HERE/'transfer.txt').read_text().splitlines())
    print('PASS independent materials, levels, projection bounds, controls and decisions')
