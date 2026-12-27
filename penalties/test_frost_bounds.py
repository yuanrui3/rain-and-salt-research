"""Interval controls and an independent decimal check on selected storm pairs."""
from decimal import Decimal as D, localcontext
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
import numpy as np
import frost_local as loc

base = loc.base


def oracle(features,frost,step,net):
    def multiply(x,y):
        values = [a*b for a in x for b in y]
        return min(values),max(values)
    def add(x,y):
        return x[0]+y[0],x[1]+y[1]
    def affine(xs,w,bias):
        low = high = D(float(bias))
        for (x,y),weight in zip(xs,w,strict=True):
            a,b = x*weight,y*weight
            low += min(a,b)
            high += max(a,b)
        return low,high
    def tanh(t):
        z = (2*t).exp()
        return (z-1)/(z+1)
    f = D(float(frost))
    delta = D(float(step))
    interval = max(D(0),f-delta),min(D(1),f+delta)
    xs = [(D(float(x)),)*2 for x in features]+[tuple(2*x-1 for x in interval)]
    ds = [(D(0),)*2]*8+[(D(2),)*2]
    for i in range(1,4):
        xout,dout = [],[]
        for w,bias in zip(net[f'w{i}'],net[f'b{i}'],strict=True):
            lo,hi = affine(xs,w,bias)
            slope = affine(ds,w,0)
            if i==3:
                cap = D('1.5')
                def clip(t):
                    return min(cap,max(-cap,t))
                values = clip(lo),clip(hi)
                if lo>cap or hi< -cap:
                    slope = (D(0),)*2
                elif lo<= -cap or hi>=cap:
                    slope = min(0,slope[0]),max(0,slope[1])
            else:
                values = tanh(lo),tanh(hi)
                options = [1-t*t for t in values]
                if lo<=0<=hi:
                    options.append(D(1))
                slope = multiply(slope,(min(options),max(options)))
            xout.append(values)
            dout.append(slope)
        xs,ds = xout,dout
    deriv = [add(x,multiply(interval,y)) for x,y in zip(xs,ds,strict=True)]
    rough = max(abs(D(.42)+D(.16)*v) for v in deriv[2])
    normal = D(.14)*sum(max(t*t for t in ch) for ch in deriv[:2]).sqrt()
    return float(rough),float(normal)


def observer():
    _,gates,_ = base.inputs()
    indices = np.flatnonzero(gates.any(axis=1))[[0,-1]]
    features = loc._features(loc.M.S.UV,np.zeros(16),100)[:,:8]
    net = {k:[[D(float(a)) for a in row] for row in w.T] if k.startswith('w') else w
           for k,w in loc.M.S.MODEL.items() if k in ('w1','w2','w3','b1','b2','b3')}
    seen = set()
    def check(arm,raw,step,rates):
        assert (arm,step) not in seen
        seen.add((arm,step))
        with localcontext() as ctx:
            ctx.prec = 60
            for i in indices:
                for j in range(4):
                    expected = [oracle(x,raw[i,j],step,net) for x in features]
                    np.testing.assert_allclose(rates[i,j],expected,atol=2e-13,rtol=1e-12)
    return seen,check


def controls():
    toy = dict(w1=np.array([[1.,-2.]]),w2=np.array([[2.],[-1.]]),w3=np.array([[1.,0.,-1.]]))
    truth = [1.94,.14*np.hypot(9.5,1.5)]
    np.testing.assert_allclose(base.constants(toy),truth)
    np.testing.assert_allclose(list(map(float,base.independent(toy))),truth)
    for bits in base.BITS:
        k = np.array(truth)
        gates = np.array([[0.]*4,[1.]*4])
        np.testing.assert_allclose(base.limits(gates,k,bits),[np.zeros(2),4*k/(2**bits-1)])
    assert not base.m.certify(base.m.EPS,0.)
    a,b = np.array([-1.,2.]),np.array([3.,4.])
    assert loc.product((a[0],b[0]),(-2,1))==(-6,3)
    _,dy = loc.activate((a,b),(np.ones(2),np.ones(2)))
    assert dy[1][0]==1 and dy[1][1]<1
    _,dc = loc.clip((a,b),(-np.ones(2),np.ones(2)))
    assert dc[0].tolist()==[-1,0] and dc[1].tolist()==[1,0]
    _,edge = loc.clip((np.array([1.5]),np.array([2.])),(np.array([1.]),np.array([2.])))
    assert edge[0][0]==0 and edge[1][0]==2
    x,y = np.r_[a,1.],np.r_[b,1.]
    norm = np.linalg.norm
    assert norm(x/norm(x)-y/norm(y))<=norm(x-y)


def verify():
    controls()
    seen,check = observer()
    out = StringIO()
    with redirect_stdout(out):
        base.report()
        loc.report(check)
    assert len(seen)==4
    lines = out.getvalue().splitlines()
    assert len(lines)==13
    for i,title in enumerate(('FrostInputBound','FrostLocal')):
        paper = Path(__file__).with_name(title+'.md').read_text().splitlines()
        if i==0:
            for value in lines[0].split()[1:]:
                assert sum(value in line for line in paper)==1
        for entry in lines[1+6*i:7+6*i]:
            bits,group,*cells = entry.split()
            assert paper.count('| '+' | '.join([bits,group.title(),*cells])+' |')==1
    print(out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
