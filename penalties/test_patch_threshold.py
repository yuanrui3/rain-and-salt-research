"""Sorted-block count oracle and direct simulation near each threshold."""
from fractions import Fraction as F
from math import exp,floor
from pathlib import Path
from bisect import bisect_right
import numpy as np
from patch_reset import advance,study,load_model
from test_patch_reset import air
from test_patch_normal import scalar


def frost(v):
    return floor(.5+216.75*exp(-.46-.12*air(float(v))))


def simulate(depth,q):
    ids = np.arange(len(q))
    if len(depth)<=64:
        i,j = np.indices((len(depth),len(q))).reshape(2,-1)
    else:
        i,j = np.r_[ids,ids+1],np.tile(ids,2)
    x = np.array(depth,float)[i]
    v = np.array(q,float)[j]
    z = np.column_stack((-x,np.ones_like(x)))
    events = np.tile([0.,1.,3600.,0.,0.,0.,.5,4.,0.,0.,0.],(len(i),1))
    events[:,3] = air(v)
    z = advance(z,events,0)
    np.testing.assert_array_equal(z[:,0]<0,i>j)
    events[:,3] = air(-2.)
    y = advance(z,events,0)
    assert (y[:,0]<-1.6).all()
    np.testing.assert_array_equal(study.SURFACE.packed(y)[:,2],(i>j)*np.array(list(map(frost,q)))[j])


def verify(m,rows):
    delta = F(1,25*(m-1))
    depth = [F(49,50)+i*delta for i in range(m)]
    q = [(a+b)/2 for a,b in zip(depth,depth[1:])]
    simulate(depth,q)
    def expect(name,n,mix=0,span=0,wrong=0,high=0,asks=0):
        assert next(rows).split()==list(map(str,(m,m-1,name,n,mix,span,wrong,high,asks)))
    expect('exact',m)
    expect('index',m)
    expect('aware',2,asks=m*len(q))
    for bits in (8,9):
        step = F(8,5*(2**bits-1))
        groups = {}
        for x in depth:
            centre = floor(x/step+F(1,2))*step
            groups.setdefault(centre,[]).append(x)
        mix = span = wrong = high = asks = extra = 0
        for centre,xs in groups.items():
            lo,hi = centre-step/2,centre+step/2
            for v in q:
                a = bisect_right(xs,v)
                count = a if centre>v else len(xs)-a
                if count:
                    wrong += count
                    high = max(high,frost(v))
                if 0<a<len(xs):
                    mix += 1
                    span = max(span,frost(v))
                    asks += len(xs)
                else:
                    assert count==0
                if floor(v/step+F(1,2))*step==centre:
                    assert lo<=v<hi
                    extra += len(xs)
                else:
                    assert count==0
        expect(bits,len(groups),mix,span,wrong,high)
        expect(str(bits)+'-grid',len(groups),asks=asks)
        expect(str(bits)+'-interval',len(groups),asks=extra)


def check():
    rows = iter(Path(__file__).with_name('patch-threshold.txt').read_text().splitlines())
    low,high = frost(1.02),frost(.98)
    model = load_model()
    peak = []
    for mode in ('neural','reference'):
        d = scalar(model,mode,100)[:,0,2]
        y = np.trunc(.5+255*(.09+.42*np.arange(len(d))/255+.16*d))
        peak.append(int(min(abs(y[low:high+1]-y[0]))))
    assert next(rows).split()==['range',*map(str,[low,high,*peak])]
    for m in (4,16,64,256,1024):
        verify(m,rows)
    assert not list(rows)


if __name__=='__main__':
    check()
