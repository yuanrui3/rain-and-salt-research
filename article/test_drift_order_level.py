"""Check decoded levels by scalar rounding and explicit block indices."""
from itertools import product
import numpy as np
from drift_order_filter_oracle import indices,mean_unit,independent,metrics,signed,reconstruct
from drift_order_level import store,PLAN,sha256,HERE,predictions,unit,blocks

assert __debug__ and sha256((HERE/'DriftOrderLevelPlan.md').read_bytes()).hexdigest()==PLAN
lines = iter((HERE/'drift-order-level.txt').read_text().splitlines()[1:])
for k,x,f in predictions():
    before = metrics(x)[0]
    for g,b,h in product(['linear','power'],[12,16],[2,4]):
        groups = indices(h)
        t = mean_unit(x,groups)
        ref,a = metrics(t)
        base = independent(x,g,b,'sites',groups)
        m = 2**(b-1)-1
        for p,src in [('direct',t),('rebuilt',base)]:
            cells,idx = np.unique(src[...,:2].reshape(-1,2),axis=0,return_inverse=True)
            tab = [reconstruct(signed(float(u),g,m),signed(float(v),g,m),m,g) for u,v in cells]
            oracle = np.array(tab)[idx.ravel()].reshape(src.shape)
            exact = unit(blocks(x if p=='direct' else store(x,g,b),h))
            assert np.array_equal(store(exact,g,b),oracle)
            out,d = metrics(oracle)
            row = next(lines).split()
            assert row[:8]==list(map(str,[k,h,g,b,p,before,ref,out]))
            assert list(map(int,row[8:10]))==[np.sum((a>1e-12)&(d<=1e-12)),np.sum((a<=1e-12)&(d>1e-12))]
            err = np.sqrt(((oracle-t)**2).sum(axis=-1)).max()
            np.testing.assert_allclose([err,abs(d-a).max()],list(map(float,row[10:])),rtol=6e-13,atol=2e-15)
assert k==32 and not list(lines)
