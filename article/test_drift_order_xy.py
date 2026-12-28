"""Independent scalar replay of the two-component option."""
from fractions import Fraction as F
from math import dist,hypot
from functools import lru_cache
from collections import Counter
import numpy as np
from drift_order_xy import HERE,predictions,reconstruct
from test_drift_order_folds import rounded,scores,check_row,rejects


@lru_cache(None)
def decode(v):
    a,b,c = (rounded(x,'e') for x in v)
    s = rounded(rounded(a*a,'f')+rounded(b*b,'f'),'f')
    r = rounded(1-s,'f')
    assert r>0
    z = rounded(r,'f',True)
    wide = tuple(map(float,(a,b,z)))
    half = tuple(map(float,(a,b,rounded(z,'e'))))
    return wide,half,float(r),float(c)


for v in [(0.,0.,1.),(2**-24,-2**-24,1.),(-.125,.25,.95)]:
    for i,(_,x,r) in enumerate(reconstruct(np.array(v))):
        assert tuple(x)==decode(v)[i] and r==decode(v)[2]
try:
    list(reconstruct(np.array([1.,1.,0.])))
except ValueError:
    pass
else:
    raise AssertionError('outside disk accepted')

lines = (HERE/'drift-order-xy.txt').read_text().splitlines()
old = (HERE/'drift-order-folds.txt').read_text().splitlines()
counts = Counter()
assert len(lines)==72
for k,x,flags in predictions():
    keys,idx = np.unique(x.reshape(-1,3),axis=0,return_inverse=True)
    vectors = [tuple(map(float,v)) for v in keys]
    oracle = [decode(v) for v in vectors]
    prior = np.array([v[3] for v in oracle])[idx.reshape(-1)]
    raw = x.astype(np.float16).astype(np.float64)
    assert np.array_equal(prior,raw[...,2].ravel())
    for n,(mode,v,r) in enumerate(reconstruct(raw)):
        cells = [z[n] for z in oracle]
        expected = np.array(cells)[idx.reshape(-1)].reshape(v.shape)
        assert r==min(z[2] for z in oracle) and np.array_equal(v,expected)
        fields = lines[2*k+1+n].split()
        check_row(' '.join(fields[:7]),k,mode,*scores(expected),flags)
        assert int(fields[7])==np.count_nonzero(prior!=expected[...,2].ravel())
        e = max(dist(a,b) for a,b in zip(cells,vectors,strict=True))
        d = max(abs(hypot(*a)-1) for a in cells)
        np.testing.assert_allclose([r,e,d],list(map(float,fields[8:])),rtol=1e-12,atol=1e-15)
        if k:
            for offset,src in enumerate(['base','wide']):
                orig = old[1+5*k+offset].split()
                assert orig[1]==src
                counts[mode,src,orig[5]+fields[5]] += 1
                counts[mode,src,'joint'] += int(orig[6]!=fields[6])
        if k==29:
            assert fields[5]==('L' if n==0 else 'H')
for row in lines[-4:]:
    mode,src,*values = row.split()
    assert list(map(int,values))==[counts[mode,src,a+b] for a in 'LTH' for b in 'LTH']+[counts[mode,src,'joint']]
