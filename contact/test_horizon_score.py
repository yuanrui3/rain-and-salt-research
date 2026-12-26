"""Check both milestones on invented outputs."""
from itertools import product
from horizon import counts
from horizon_score import profile, summarize
for n in range(1,6):
    for table in product(range(3),repeat=n+1):
        if len(set(table))>1:
            assert profile(table) == tuple(counts(table,range(n)).values())
    assert profile((0,)+(1,)*n).index(1+sum(i*i for i in range(1,n+1)))==n-1
assert profile(tuple(x*x for x in range(256))) == (5559681,)*255
assert summarize([(0,1)]*8+[(2,254)]*8) == (8,'8 | 0 / 1.0 / 2 | 1 / 127.5 / 254')
assert summarize([(1,1)]*9+[(2,3)]*7)[0]==9
try:
    profile((0,0,0))
except ValueError:
    pass
else:
    raise AssertionError('Constant control accepted')
print('Independent partition refinement, sharp horizon and summary checks passed.')

from horizon_distance import full_horizon
for n in range(1,7):
    for v in product(range(2),repeat=n+1):
        if len(set(v))>1:
            series = profile(v)
            assert full_horizon(v)==series.index(series[-1])
assert full_horizon((0,)+(1,)*255)==254
print('Pair distance agrees on binary fixtures and the 255-edge worst case.')
