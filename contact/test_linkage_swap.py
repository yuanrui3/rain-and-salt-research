"""Reconstruct the winning assignment, then use direct contrast differences."""
from linkage_swap import HERE,sha256,PLAN,one,np
from test_linkage import bins,costs,d,replay_order,evaluate

assert __debug__ and sha256((HERE/'LinkageSwapPlan.md').read_bytes()).hexdigest()==PLAN
rows=(HERE/'linkage-swap.txt').read_text().splitlines()
assert len(rows)==2
seeds,scored,moved,k,swaps,early,late,repeat,order=rows[-1].split()
assert (seeds,scored)==('19','42014')
lower=(HERE/'linkage.txt').read_text().splitlines()[-1].split()[1]
assert moved==lower=='44' and k=='15'
ids=one(bins,costs,int(k))[-1].copy()
for step in swaps.split('/'):
    i,j=map(int,step.split(','))
    ids[[i,j]]=ids[[j,i]]
    assert sorted(ids)==list(range(221))
    assert all(d(s,t)<=1 for s,t in enumerate(ids))
    assert all(set(ids[g])==set(g) for g in bins)
assert list(ids)==list(map(int,order.split(',')))
assert np.count_nonzero(ids!=np.arange(221))==int(moved)
replay_order(ids)
for t,z in zip([3,7,8],[early,late,repeat]):
    assert f'{float(evaluate(bins,costs[t],ids)):.14e}'==z
