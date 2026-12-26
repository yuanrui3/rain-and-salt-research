"""Check candidate minima and simultaneous raw changes on invented paths."""
from itertools import combinations
import numpy as np
from audit_floor import oracle,reverse_support
from floor_bound import distances,floor


for components in (1,3):
    v = np.random.default_rng(71).uniform(.1,.9,(8,16,components))
    if components==3:
        v /= np.linalg.norm(v,axis=-1,keepdims=True)
    d = distances(v)
    count = 0
    for size in range(2,9):
        for support in combinations(range(8),size):
            for a,b in combinations(support,2):
                actual = floor(d,a,b,support)
                expected = oracle(v,a,b,support)
                assert max(abs(x-y) for x,y in zip(actual[:2],expected[:2],strict=True))<1e-12
                count += 1
    assert count==1792

def canonical(j,f):
    return (min(j,240),f) if j>10 and f>0 else (0,0)

groups = [(0,0,[(0,0,240),(1,1,1)]),(0,0,[(0,0,239),(0,1,1),(1,0,10)])]
seen,start = reverse_support([(239,1),(10,1)],groups,canonical)
assert start==[(241,2),(11,2)]
assert seen==[{(239,1),(240,2)},{(11,2),(11,1),(0,0)}]
try:
    reverse_support([(239,1),(10,0)],groups,canonical)
except ValueError:
    pass
else:
    raise AssertionError('Corrupt reverse path accepted')
print('PASS 3,584 independent two-point checks and atomic reverse support')
