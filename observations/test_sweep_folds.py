"""Exhaustively group small balanced assignments by fold quotas."""
from itertools import permutations
from random import Random
from sweep_folds import bounds, optimum

rng = Random(7212)
choices = sorted(set(permutations((0,1,2,3)*2)))
for sizes in [(1,2,2,3),(5,1,1,1),(3,5),(4,4),(2,6),(7,1)]:
    for width in (0,1,50,10**22):
        parts = [[[rng.randint(-width,width) for _ in range(4)] for _ in range(n)] for n in sizes]
        expected = {}
        rows = sum(parts,[])
        for ids in choices:
            m = []
            start = 0
            for n in sizes:
                segment = ids[start:start+n]
                m.append(tuple(segment.count(j) for j in range(4)))
                start += n
            if any(max(q)-min(q)>1 for q in m):
                continue
            total = sum(row[j] for row,j in zip(rows,ids,strict=True))
            expected.setdefault(tuple(m),[]).append(total)
        assert bounds(parts)=={m:(min(v),max(v)) for m,v in expected.items()}
assert optimum([[1,2,3,4]],(0,0,0,1))==4
