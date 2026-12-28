"""Cross-check the two-site calculation by recomputing full joined vectors."""
import numpy as np
import compare
if not __debug__:
    raise SystemExit("Enable assertions")
a,x=compare.scores(8)
b,y=compare.scores(10)
ix=np.flatnonzero(a&b)
i,j=np.triu_indices(len(ix),1)
assert len(i)==5995
p=np.broadcast_to(np.arange(len(ix)),(len(i),len(ix))).copy()
p[np.arange(len(i)),i]=j
p[np.arange(len(i)),j]=i
for u,v,expected in zip(x,y,[(2829,2829),(3538,3538),(3212,1480)],strict=True):
    vals,counts=compare.split(a,b,u,v)
    late=v[ix][p]
    np.testing.assert_allclose(late.mean(axis=1),vals[1],atol=1e-14,rtol=0)
    delta=late-u[ix]
    np.testing.assert_allclose(delta.mean(axis=1),vals[4],atol=1e-14,rtol=0)
    up=(delta>compare.EPS).sum(1)
    down=(delta< -compare.EPS).sum(1)
    got=(((up!=counts[0])|(down!=counts[1])).sum(),(up>counts[0]).sum())
    assert got==expected
    print('PASS',*got)
