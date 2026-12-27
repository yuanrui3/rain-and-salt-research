"""Independent active-time enumeration and registered wave check."""
from math import ceil,floor
from pathlib import Path
import numpy as np
from patch_between import observations,fixture,load_model,N
from patch_codec import dictionary
from test_patch_silent import crossing,rime,advance,study
from test_patch_normal import scalar,smooth


def oracle(events,step,r,decoded):
    records = []
    stride = step or 1
    for j,e in enumerate(events):
        v = 1/crossing((-1.,0.),e)
        value = rime(e,step,r)
        for i in np.flatnonzero(abs(decoded-np.arange(N))>=4):
            a,b = (1600+i)/1000,(1600+decoded[i])/1000
            lo = max(0,floor((min(a,b)-1.6)/v/stride))
            hi = min(11040//stride,ceil(max(a,b)/v/stride))
            for tick in range(lo,hi+1):
                t = stride*tick
                f = value(t)
                def pair(x):
                    h = x-t*v
                    return floor(.5+255*smooth(h/1.25)),floor(.5+216.75*f*smooth(h/1.6))
                p,q = pair(a),pair(b)
                if max(abs(x-y) for x,y in zip(p,q))>1:
                    records.append((t,i,j,*p,*q))
    return sorted(records)


def audit(records,basis):
    def pixels(c,f):
        g = smooth((c/255-.04)/.9)
        x,y,b = (basis[f]*g).T
        n = np.stack((.14*x,.14*y,np.ones_like(x)),axis=1)
        n /= np.sqrt((n*n).sum(axis=1))[:,None]
        return np.trunc(255*(.09+.42*g*f/255+.16*b)+.5),np.trunc((n+1)*127.5+.5)
    costs = {}
    affected = []
    high = [1,1]
    for row in records:
        p,q = row[3:5],row[5:]
        if (p,q) not in costs:
            if basis is None:
                d = [abs(x-y) for x,y in zip(p,q)]
            else:
                d = [int(abs(x-y).max()) for x,y in zip(pixels(*p),pixels(*q))]
            costs[p,q] = d
        d = costs[p,q]
        if max(d)>1:
            affected.append(row)
            high = list(map(max,high,d))
    return [len({x[1] for x in affected}),len({x[1:3] for x in affected}),
            *high,*(affected[0] if affected else [-1]*7)]


def check():
    assert max(255*1.5/1250,216.75*1.5/1600)*3<1
    model = load_model()
    bases = {m:np.concatenate([scalar(model,m,p) for p in (100,0,142,251)],axis=1)
             for m in ('neural','reference')}
    starts,reps = dictionary()
    decoded = np.array(reps)[np.searchsorted(starts,np.arange(N),side='right')-1]
    rows = iter(Path(__file__).with_name('patch-between.txt').read_text().splitlines())
    for name,e in fixture(model)[2].items():
        for step in (0,10):
            for r in (0.,.5,1.):
                if name=='cold':
                    start = np.tile([-1.6,r],(len(e),1))
                    assert (advance(start,e,step)[:,0]<-1.6).all()
                    records = []
                else:
                    records = oracle(e,step,r,decoded)
                assert records==sorted(map(tuple,observations(e,step,r,decoded)))
                assert all(x[0]%60 for x in records)
                for mode in ('input','neural','reference'):
                    row = next(rows).split()
                    assert row[:4]==[name,str(step),str(r),mode]
                    result = audit(records,bases.get(mode))
                    assert list(map(int,row[4:]))==result
                    if result[0]:
                        t,i,j = result[4:7]
                        z = np.array([[-(1600+k)/1000,r] for k in (i,decoded[i])])
                        forcing = np.tile(e[j],(2,1))
                        forcing[:,2] = t
                        y = advance(z,forcing,step)
                        np.testing.assert_array_equal(study.SURFACE.packed(y)[:,[0,2]].ravel(),result[7:])
    assert not list(rows)


if __name__=='__main__':
    check()
