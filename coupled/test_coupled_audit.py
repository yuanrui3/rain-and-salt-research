"""Fault controls for ordering, paired resampling and signed contrasts."""
from coupled_audit import ROOT,indices,check,interval,metrics,reduce_draws,np

assert __debug__
with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
baseline=check(data)
perm=np.random.default_rng(884).permutation(1536)
shuffled={k:v[perm] for k,v in data.items() if v.shape and v.shape[0]==1536}
assert np.array_equal(check(shuffled),baseline)

def reject(record):
    try:
        indices(record)
    except ValueError:
        return
    raise AssertionError('accepted invalid pairs')

reject({k:v[:-1] for k,v in shuffled.items()})
for name,value in [('wet_first',data['wet_first'][1]),('group',1),('split','test')]:
    bad=data[name].copy()
    bad[0]=value
    reject({**data,name:bad})

t=np.zeros((2,2,1,2,4))
t[...,2]=1
p=t.copy()
p[0,1,0,:,3]=[.5,0.]
p[1,1,0,:,3]=[0.,.5]
p[0,0,0,:,3]=[.25,.25]
p[0,1,0,0,:3]=[1,0,0]
np.testing.assert_allclose(metrics(p,t),[[.25,22.5,.5,.25]],atol=1e-12,rtol=0)
# Swapping the two histories exchanges equal and opposite contrasts.
np.testing.assert_allclose(metrics(p[::-1],p),[[.5,45,1.,.5]],atol=1e-12,rtol=0)
assert not np.array_equal(metrics(p.swapaxes(0,1),t),metrics(p,t))

ids=np.random.default_rng(5517).integers(0,128,size=(5000,128))
for j in (0,18):
    pair=baseline[j+17]-baseline[j+8]
    independent=np.percentile(pair[ids].mean(axis=1),[2.5,97.5],axis=0).T
    np.testing.assert_allclose(interval(pair)[:,1:],independent,atol=1e-12,rtol=0)

# Two invented nights with identical phase. All four ordered resamples.
# Correct differences -4 and 2, mispaired differences -1 and -1.
draws=np.array([[0,0],[0,1],[1,0],[1,1]])
left=np.array([[1.],[4.]])
right=np.array([[5.],[2.]])
valid=reduce_draws(left-right,draws)
broken=reduce_draws(left-right[::-1],draws)
np.testing.assert_allclose(valid,[[-1,-3.775,1.775]],atol=1e-12,rtol=0)
np.testing.assert_array_equal(broken,[[-1,-1,-1]])
