"""Scalar thaw, first phase mismatch and independent material lookup."""
from pathlib import Path
from functools import lru_cache
from math import ceil
import numpy as np
from patch_reserve import batch,fixture,load_model
from test_patch_timing import crossing
from test_patch_normal import scalar,path,smooth
from test_patch_reset import code


def check():
    model = load_model()
    bases = [np.concatenate([scalar(model,m,p) for p in (100,0,142,251)],axis=1)
             for m in ('neural','reference')]
    @lru_cache(None)
    def pixel(c,f):
        g = smooth((c/255-.04)/.9)
        result = []
        for base in bases:
            x,y,b = (g*base[f]).T
            v = np.stack((.14*x,.14*y,np.ones_like(x)),axis=1)
            n = v/np.sqrt((v*v).sum(axis=1))[:,None]
            result.append(np.column_stack((np.trunc(.5+255*(.09+.42*g*f/255+.16*b)),
                                           np.trunc(127.5*(1+n)+.5))))
        return np.stack(result).astype(np.int16)
    rows = iter(Path(__file__).with_name('patch-reserve.txt').read_text().splitlines())
    _,_,events = fixture(model)
    for name in ('thaw','cold'):
        e = events[name]
        for step in (0,10):
            for r in (0.,.5,1.):
                actual,signals = batch(e,step,r)
                for k,d in enumerate((1.6,1.61,1.7,2.,3.2,4.8)):
                    assert code((-d,r))==code((-1.6,r))
                    z = np.array([list(path((-d,r),event,bool(step))) for event in e])
                    np.testing.assert_allclose(z.transpose(1,0,2),actual[:,k],atol=1e-10,rtol=0)
                    pairs = np.array([[code(q) for q in series] for series in z])
                    np.testing.assert_array_equal(pairs.transpose(1,0,2),signals[:,k])
                    if k==0:
                        ref,flags = pairs,z[:,:,0]<0
                    mismatch = flags!=(z[:,:,0]<0)
                    if name=='thaw':
                        for j,event in enumerate(e):
                            lo,hi = [ceil(crossing((-x,r),event)/60) for x in (1.6,d)]
                            assert list(np.flatnonzero(mismatch[j])+1)==list(range(lo,min(185,hi)))
                    else:
                        assert not mismatch.any() and np.array_equal(ref,pairs)
                    delta = abs(ref-pairs)
                    expected = [mismatch.any(axis=1).sum(),(delta>1).any(axis=(1,2)).sum(),
                                *delta.max(axis=(0,1))]
                    peak = np.zeros((2,2),int)
                    times = np.full((2,len(e)),185)
                    for j,t in zip(*np.where(delta.any(axis=2))):
                        diff = abs(pixel(*ref[j,t])-pixel(*pairs[j,t]))
                        peak = np.maximum(peak,np.stack((diff[:,:,0].max(axis=1),
                                                         diff[:,:,1:].max(axis=(1,2))),axis=1))
                        hits = diff.max(axis=(1,2))>1
                        times[hits,j] = np.minimum(times[hits,j],t+1)
                    for m,first in enumerate(times):
                        found = np.where(first<185)[0]
                        witness = min(((first[j],j) for j in found),default=(-1,-1))
                        before = never = 0
                        for j in found:
                            changed = np.flatnonzero(mismatch[j])
                            if not len(changed):
                                never += 1
                            elif first[j]<1+changed[0]:
                                before += 1
                        expected.extend([len(found),*peak[m],*witness,before,never])
                    row = next(rows).split()
                    assert row[:4]==[name,str(step),str(r),str(d)]
                    assert list(map(int,row[4:]))==expected
    assert not list(rows)


if __name__=='__main__':
    check()
