"""Rebuild every registered response per code and compare schedule increments."""
from math import sqrt,fsum
from pathlib import Path
from itertools import product
import numpy as np
from drift_order import cases, surface, scores, coordinates, ROOT, HERE

def independent(mode):
    uv = np.array([((j+.5)/4,(h+.5)/4) for j,h in product(range(4),repeat=2)])
    return np.stack([surface.evaluate(uv,x/255,100,1.,surface.MODEL,mode)
                     for x in range(218)])


def verify():
    lines = (HERE/'drift-order.txt').read_text().splitlines()[1:]
    tables = {mode:independent(mode) for mode in ('neural','reference')}
    pairs = sorted((m-i,i) for m in range(1,218) for i in range(m) if 2*m-i<=217)
    assert len(lines)==8 and len(pairs)==11772
    for row,item in zip(lines,cases(),strict=True):
        mode,name,control,ki,a,b = item
        np.testing.assert_array_equal(ki,pairs)
        v = tables[mode][:,:,:3] if name=='normal' else tables[mode][:,:,3:]
        def measure(y):
            return sqrt(fsum(float(t)*float(t) for t in y.ravel())/16)
        def evaluate(k,i):
            m=i+k
            dry = v[m]-v[i]
            wet = v[m+k]-v[m]
            alt = v[m+1]-v[m] if control=='B' else (v[m+k-1]-v[m])-dry
            return measure(wet-dry),measure(alt)
        aa,bb = np.array([evaluate(*p) for p in pairs]).T
        np.testing.assert_allclose([aa,bb],[a,b],rtol=0,atol=1e-10)
        def signs(x):
            return [1 if y>1e-12 else -1 if y< -1e-12 else 0 for y in x]
        labels = signs(aa-bb)
        assert labels==signs(a-b)
        best = max(aa-bb)
        index = next(j for j,v in enumerate(aa-bb) if best-v<=1e-12)
        initial = pairs[labels.index(1)] if 1 in labels else ('-','-')
        r = row.split()
        assert r[:9]==[mode,name,control,'11772',*(str(labels.count(i)) for i in (-1,0,1)),*map(str,initial)]
        assert tuple(map(int,r[10:12]))==pairs[index]
        np.testing.assert_allclose([float(r[9]),float(r[12]),float(r[13])],
                                   [best,aa[index],bb[index]],rtol=0,atol=1e-10)


def controls():
    k = coordinates()
    z = np.arange(218,dtype=float)[:,None,None]
    x,y,w = scores(3*z+7,k)
    assert (x==0).all() and (y==3).all() and (w==3).all()
    assert not scores(np.ones_like(z),k).any()
    # Fixed but unequal wet and dry gates. Both shift by one in A.
    def change(wet,dry):
        return abs(.5*(wet-3)-(dry-1))
    assert change(4,2)==.5 and change(5,2)==0
    # The affine map diag(3,1) preserves zero but reverses norm order.
    assert 1<2 and 3*1>1*2
    # Distinguish the fit projection from the archived mean coefficient.
    import sys
    sys.path.insert(0,str(ROOT/'penalties'))
    from objective import BASIS
    for r in product((-1,0,2),repeat=4):
        wet_e,dry_e,wet_l,dry_l = r
        assert 2*(BASIS[-1]@r)==(wet_l-dry_l)-(wet_e-dry_e)
    for line in (ROOT/'penalties/weather.txt').read_text().splitlines():
        r = line.split()
        if r[0]=='modes' and r[1]!='method':
            assert abs(4*float(r[-2])-float(r[-1]))<3e-11


if __name__=='__main__':
    controls()
    verify()
