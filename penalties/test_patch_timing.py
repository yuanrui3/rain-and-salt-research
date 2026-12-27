"""Scalar thaw flux and residue intervals between the first two liquid samples."""
from math import ceil,floor
from pathlib import Path
import numpy as np
from test_patch_return import smooth
from test_patch_replay import reconstruct
from patch_timing import fixture,load_model,series


def crossing(z,e):
    off,fetch,_,air,water,sun,sky,wind,rain,rh,frost = e
    flow = wind*(.12+.88*(off+fetch-off*fetch))
    liquid = rain*smooth(.5+.5*air)
    tr = 11+.34*flow+1.16*liquid
    mix = .57+2.15*off+.34*flow+.9*liquid
    day = max(sun,0)
    net = 224*day*(1-.72*sky)-20*(1-smooth(6*day))*(1-.84*sky)+tr*air+mix*water
    assert net>0
    return max(0.,-z[0]*306000/net)


def check():
    z,_,events = fixture(load_model())
    e = events['thaw']
    rows = iter(Path(__file__).with_name('patch-timing.txt').read_text().splitlines())
    replay = Path(__file__).with_name('patch-replay.txt').read_text().splitlines()
    for step in (0,10):
        for bits in (8,9):
            def read(tag):
                row = next(rows).split()
                assert row[:3]==[str(step),str(bits),tag]
                return row[3:]
            ends = []
            for w in (z,np.array([reconstruct(q,bits,'both') for q in z])):
                times = np.array([crossing(q,event) for q,event in zip(w,e)])
                if step:
                    times = 10*np.ceil(times/10)
                masks = np.arange(11041)[:,None]<times
                state,measured,when = series(w,e,step)
                np.testing.assert_array_equal(masks,measured)
                np.testing.assert_allclose(times,when,atol=1e-8,rtol=0)
                ends.append((times,state))
            (a,x),(b,y) = ends
            ids = np.flatnonzero(a>0)
            assert len(ids)==21 and max(a.max(),b.max())<=11040 and np.array_equal(a>0,b>0)
            counts = {d:np.zeros(d,int) for d in (10,30,60,300)}
            union = []
            total = changed = 0
            for j in ids:
                lo,hi = sorted((ceil(a[j]),ceil(b[j])))
                if hi>lo:
                    union.append(j)
                for d,v in counts.items():
                    v[list({k%d for k in range(lo,hi)})] += 1
                for k in range(lo,hi):
                    total += 1
                    h,r = min(tuple(x[k,j]),tuple(y[k,j]))
                    changed += int(max(255*smooth(-h/1.25),216.75*r*smooth(-h/1.6))>=.5)
            row = read('events')
            assert row[-1]==','.join(map(str,union))
            diff = b[ids]-a[ids]
            np.testing.assert_allclose(list(map(float,row[:-1])),
                [5,0,21,0,0,diff.mean(),abs(diff).mean(),abs(diff).max(),total,changed],atol=1e-8,rtol=0)
            for d,v in counts.items():
                np.testing.assert_allclose(list(map(float,read('offsets'))),
                    [d,v[0],v.min(),v.mean(),v.max()],atol=1e-8,rtol=0)
            match, = [s for s in replay if s.startswith(f'thaw {step} {bits} both ')]
            assert counts[60][0]==int(match.split()[11])
            for j in ids:
                np.testing.assert_allclose(list(map(float,read('melt'))),[j,a[j],b[j]],atol=1e-8,rtol=0)
    assert not list(rows)


if __name__=='__main__':
    check()
