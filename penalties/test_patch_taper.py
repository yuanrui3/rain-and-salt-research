"""Scalar survival replay and inverse-threshold quantization audit."""
from math import asin,exp,floor,sin
from pathlib import Path
import numpy as np
from test_patch_reset import air
from test_patch_return import smooth


def amplitude(v):
    return 216.75*exp(-.46-.12*air(v))


def replay(w,n):
    rows = []
    for i in range(65):
        for j in range(64):
            x = .98+i/1600
            v = .98+(j+.5)/1600
            a = amplitude(v)
            if x<v:
                # The ice has melted, there is no deposition, and cooling refreezes clean.
                rows.append([0.]*4)
                continue
            d = x
            minimum = d
            product = 1.
            for step in (-v/n,2/n):
                for _ in range(n):
                    end = d+step
                    minimum = min(minimum,end)
                    product *= smooth(min(d,end)/w)
                    d = end
            assert d>=1.6
            rows.append([a*smooth((x-v)/w),a,a*smooth(minimum/w),a*product])
    return np.array(rows).reshape(65,64,4)


def inversion(w):
    largest = np.zeros(16,int)
    d = (2**np.arange(1,17)-1)[:,None]
    for j in range(64):
        v = .98+(j+.5)/1600
        a = amplitude(v)
        # Threshold t raises the exact result from t to t+1.
        t = np.arange(floor(a+.5))
        crossings = np.array([v+w*(.5+sin(asin(2*(i+.5)/a-1)/3)) for i in t])
        crossings = crossings[crossings<1.02]
        if not len(crossings):
            assert a*smooth((1.02-v)/w)<.5
            continue
        u = d*((crossings-.98)/.04)
        assert np.min(abs(u+.5-np.round(u+.5)))>1e-10
        centres = .98+.04*np.floor(u+.5)/d
        assert np.min(abs(centres-crossings))>1e-14
        decoded = np.searchsorted(crossings,centres)
        # On each flat portion the decoded value increases. Endpoints are exact.
        err = decoded-np.arange(len(crossings))
        largest = np.maximum(largest,np.maximum(abs(err),abs(err-1)).max(axis=1))
    safe = next(b for b in range(1,17) if .03*amplitude(.98)<=w*(2**b-1))
    return [safe,next(i+1 for i,v in enumerate(largest) if v<=1),*largest]


def check():
    rows = iter(Path(__file__).with_name('patch-taper.txt').read_text().splitlines())
    for w in (.001,.005,.02):
        for n in (1,2,10,60):
            z = replay(w,n)
            for k,label in enumerate(('hard','minimum','product'),1):
                row = next(rows).split()
                assert row[:3]==[str(w),str(n),label]
                x,y = z[:,:,0],z[:,:,k]
                diff = np.abs(np.floor(.5+x)-np.floor(.5+y))
                raw = np.abs(x-y)
                count,peak,i,j = map(int,row[3:7])
                assert np.count_nonzero(diff)==count and diff.max()==diff[i,j]==peak
                u,v = map(int,row[8:])
                np.testing.assert_allclose([raw.max(),raw[u,v]],float(row[7]),atol=1e-8,rtol=0)
        row = next(rows).split()
        assert row[:2]==['bits',str(w)]
        assert list(map(int,row[2:]))==inversion(w)
    assert not list(rows)


if __name__=='__main__':
    check()
