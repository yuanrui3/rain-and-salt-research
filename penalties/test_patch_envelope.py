"""Scalar optimization, full local grids, and the one-minute stress probe."""
from math import exp,ceil
from pathlib import Path
import numpy as np
from patch_envelope import MAX,STRESS,fixture,load_model,evaluate
from test_patch_return import smooth,path
from test_patch_memory import codes
from patch_local import branch


def maximum(depth,speed,decay,hours):
    def value(t):
        return 216.75*smooth((depth+t*speed)/1.6)*exp(-decay*t)
    left = 0.
    right = min(hours,max(0.,(1.6-depth)/speed))
    for _ in range(110):
        a,b = (2*left+right)/3,(left+2*right)/3
        if value(a)<value(b):
            left = a
        else:
            right = b
    return max(value(0),value(left),value(right))


def audit(q,e):
    h,r = q
    errors,gains,witness = evaluate(q,e)
    if h>=0:
        assert not errors.any() and witness is None
        return
    speed = (h-next(path(q,e,False))[0])*60
    expected = [216.75,maximum(-h,speed,.23,184/60),maximum(-h,2.,.23,100)]
    np.testing.assert_allclose(gains,expected,atol=1e-10,rtol=0)
    _,f,d = codes(q)
    all_ids = np.arange(MAX+1)
    keep = all_ids[np.trunc(.5+(all_ids/MAX)*d)==f]
    a,b = keep[0],keep[-1]
    obs = branch(q,e)[1]
    for j,src in enumerate((keep,all_ids)):
        for bits in range(17):
            keys = np.arange(len(src))*(2**bits)//len(src)
            _,first,n = np.unique(keys,return_index=True,return_counts=True)
            y = np.repeat(src[first+(n-1)//2],n)
            selected = y[keep-src[0]]
            orig = y[len(src)-1-np.argmin(abs(src[::-1]/MAX-r))]
            if j==0:
                assert ((selected>=a)&(selected<=b)).all() and a<=orig<=b
            direct = [abs(keep-selected).max()/MAX,abs(orig/MAX-r)]
            np.testing.assert_array_equal(errors[j,bits],direct)
            for k,distance in enumerate(direct):
                peak = ceil(distance*expected[1])
                assert obs[j,bits,k*2+1]<=peak
                assert [ceil(distance*x) for x in gains]==[ceil(distance*x) for x in expected]
            if j==0 and bits==5:
                def code(x):
                    off,fetch,seconds,temp,water,sun,cloud,wind,rain,rh,frost = STRESS
                    assert seconds==60 and off==rain==frost==0 and fetch==1 and sun<0
                    net = (11+.34*wind)*temp+(.57+.34*wind)*water-20*(1-.84*cloud)
                    end = h+seconds*net/306000
                    u = rh/100
                    return codes((end,u+(x/MAX-u)*exp(-.23/60)))[1]
                ends = sorted(set(first)|set(first+n-1))
                records = [(i,code(keep[i]),code(selected[i])) for i in ends]
                i,x,y0 = max(records,key=lambda v:abs(v[1]-v[2]))
                assert witness==(abs(x-y0),keep[i],selected[i],x,y0)
    return witness


if __name__=='__main__':
    z,_,events = fixture(load_model())
    report = Path(__file__).with_name('patch-envelope.txt').read_text().splitlines()
    measured = []
    cases = []
    for state,event in zip(z,events['cold']):
        cases.append(audit(state,event))
        err,g,_ = evaluate(state,event)
        measured.append(np.ceil(err[:,:,:,None]*g).astype(int))
    for j,x in enumerate(np.max(measured,axis=0)):
        for b,r in enumerate(x):
            assert report[19*j+b].split()==list(map(str,['bound',j,b,*r.ravel()]))
        for k in range(2):
            widths = []
            for c in range(3):
                for threshold in (1,0):
                    good = np.flatnonzero(x[:,k,c]<=threshold)
                    widths.append(good[0] if len(good) else '-')
            assert report[19*j+17+k].split()==list(map(str,['first',j,k,*widths]))
    worst = max((i for i,v in enumerate(cases) if v),key=lambda i:cases[i][0])
    assert report[-1].split()==list(map(str,['stress',cases[worst][0],sum(x[0]>1 for x in cases if x),worst,*cases[worst][1:]]))
