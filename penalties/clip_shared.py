"""Exact fixed-gain stress test with a target shared across two schedules."""
from collections import Counter
from fractions import Fraction as F
from clip_perturb import N,read,light,np


def fixture():
    pred,ref = read()
    def table(fields):
        y = light(fields,'float')[...,9:17]
        return y.transpose(0,3,4,1,2).reshape(N//2,-1)
    z = np.hstack([table(ref),table(pred['both']),table(pred['main'])])
    assert z.shape==(N//2,10) and np.min(z)>0
    rows = Counter(map(tuple,z.tolist()))
    scale = 10**9*max([64]+[v.as_integer_ratio()[1] for row in rows for v in row])
    return scale,[(count,tuple(int(F(v)*scale) for v in row)) for row,count in rows.items()]


def contrast(pair):
    (a,b),(c,d) = pair
    return a-d,b-c


def realize(pair,x):
    (a,b),(c,d) = pair
    u = max(a,c+x)
    assert a<=u<=b and c<=u-x<=d
    return u,u-x


def best(t,h,l):
    near = max(h[0],min(t,h[1]))
    far = max(l,key=lambda x:abs(x-t))
    return (near-t)**2-(far-t)**2,near,far


def cell(row,radius,cap,verify):
    assert len(row)==10
    limits = [(min(cap,max(0,v-radius)),min(cap,v+radius)) for v in row]
    pairs = list(zip(limits[::2],limits[1::2]))
    target,h0,h1,l0,l1 = map(contrast,pairs)
    options = []
    for t in target:
        a,u,v = best(t,h0,l0)
        b,w,z = best(t,h1,l1)
        options.append((a+b,a,b,(t,u,w,v,z)))
    cost,_,_,choices = min(options)
    relaxed = sum(min(o[j] for o in options) for j in (1,2))
    assert relaxed<=cost
    if verify:
        endpoints = [y for p,x in zip(pairs,choices) for y in realize(p,x)]
        def clip(x):
            return min(cap,max(0,x))
        actual = []
        for x,y in zip(row,endpoints):
            original = max(x-radius,min(y,x+radius))
            assert abs(original-x)<=radius and clip(original)==y
            actual.append(clip(original))
        t,a,b,c,d = [u-v for u,v in zip(actual[::2],actual[1::2])]
        assert cost==(a-t)**2+(b-t)**2-(c-t)**2-(d-t)**2
    return cost,relaxed


def evaluate(scale,data,k,verify=False):
    shared = relaxed = changes = 0
    for count,row in data:
        a,b = cell(row,k*(scale//10**9),scale//64,verify)
        shared += count*a
        relaxed += count*b
        changes += count*int(a>b)
    return F(shared,N*scale**2),F(relaxed,N*scale**2),changes


def run():
    scale,data = fixture()
    lo,hi = 0,100000
    assert evaluate(scale,data,lo)[0]>0
    if evaluate(scale,data,hi)[0]>0:
        print('no crossing through',hi)
    else:
        while hi-lo>1:
            m = (lo+hi)//2
            if evaluate(scale,data,m)[0]>0:
                lo = m
            else:
                hi = m
        print('bracket',lo,hi)
    for k in sorted({0,1000,10000,lo,hi}):
        a,b,n = evaluate(scale,data,k,True)
        print(k,'%.12e %.12e'%(a,b),n)


if __name__=='__main__':
    run()
