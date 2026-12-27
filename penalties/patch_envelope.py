"""Bounds for the continuous cell and the local heat-conditioned rime index."""
from math import exp,sqrt
import numpy as np
from patch_local import fixture,load_model,MAX,study,bounds,encode,decode
from cell import rates,advance

SCALE = 255*.85
STRESS = np.array([0.,1.,60.,-1000.,1.,-.5,.5,4.,0.,85.,0.])


def sensitivity(depth,v,k,limit):
    assert depth>0 and v>0 and k>0
    if depth>=1.6:
        return SCALE
    w = 1.6*k/v
    b = 6+3*w
    root = 12/(b+sqrt(b*b-48*w))
    x = max(depth/1.6,min(root,(depth+v*limit)/1.6))
    return SCALE*x*x*(3-2*x)*exp(-k*max(0.,1.6*x-depth)/v)


def endpoint_indices(a,b,lo,hi,bits):
    # Intersect the integer bins with the admitted grid.
    size = hi-lo+1
    div = 1<<bits
    cuts = lo+(np.arange(div+1,dtype=np.int64)*size+div-1)//div
    cuts = np.unique(np.clip(cuts,a,b+1))
    return np.sort(np.r_[cuts[:-1],cuts[1:]-1])


def evaluate(q,e):
    h,r = q
    out = np.zeros((2,17,2))
    if h>=0:
        return out,np.zeros(3),None
    f = int(study.SURFACE.packed(q)[2])
    a,b = bounds(h,f)
    flux,_,_,k = rates(e[None])
    gains = np.array([SCALE,sensitivity(-h,-flux[0],k[0],184/60),
                      sensitivity(-h,2.,.23,float('inf'))])
    for j,(lo,hi) in enumerate(((a,b),(0,MAX))):
        for bits in range(17):
            x = endpoint_indices(a,b,lo,hi,bits)
            vals = np.r_[x/MAX,r]
            y = decode(encode(vals,bits,lo,hi),bits,lo,hi)
            assert np.all(y[1:-1]>=y[:-2])
            out[j,bits] = [abs(x-y[:-1]).max()/MAX,abs(r-y[-1]/MAX)]
            if j==0:
                assert (y>=a).all() and (y<=b).all()
                if bits==5:
                    def run(grid):
                        z = np.column_stack((np.full(len(grid),h),grid/MAX))
                        return study.SURFACE.packed(advance(z,np.tile(STRESS,(len(grid),1)),0))[:,2].astype(int)
                    actual,predicted = run(x),run(y[:-1])
                    gap = abs(actual-predicted)
                    i = gap.argmax()
                    witness = (gap[i],x[i],y[i],actual[i],predicted[i])
    return out,gains,witness


def main():
    z,_,events = fixture(load_model())
    results = [evaluate(q,e) for q,e in zip(z,events['cold'])]
    errors,gains,stress = zip(*results)
    peaks = np.ceil(np.array(errors)[...,None]*np.array(gains)[:,None,None,None,:]).astype(int).max(axis=0)
    for j,group in enumerate(peaks):
        for b,entry in enumerate(group):
            print('bound',j,b,*entry.ravel())
        for k in range(2):
            print('first',j,k,*(next((i for i,row in enumerate(group) if row[k,c]<=t),'-')
                                for c in range(3) for t in (1,0)))
    maximum = max(t[0] for t in stress if t)
    i = next(i for i,t in enumerate(stress) if t and t[0]==maximum)
    print('stress',maximum,sum(t[0]>1 for t in stress if t),i,*stress[i][1:])


if __name__=='__main__':
    main()
