"""Brute force the switches, amplitudes and partitions on invented grids."""
from itertools import product,combinations
from bisect import bisect_right
from random import Random
from range_cover import paired,separate,stream


def constraints(source,s,paired_mode):
    for t in range(1,s+1):
        hits = []
        for r,k in source:
            hits.append((r,(k,0)))
            if r>=t:
                hits.append((r-t,(k,0 if paired_mode else 1)))
        yield hits


def valid(branches,bounds):
    for hits in branches:
        labels = {(bisect_right(bounds,r),key) for r,key in hits}
        if len(labels)!=len(hits):
            return False
    return True


def exhaustive(source,m,s):
    sizes = []
    for fn in [paired,separate]:
        branches = list(constraints(source,s,fn is paired))
        ans = fn(source,m,s)
        first = next((k for k in range(m) for cuts in combinations(range(1,m),k)
                      if valid(branches,cuts)),None)
        if first is None:
            assert ans is None
            sizes.append(m)
        else:
            assert len(ans)==first and valid(branches,ans)
            assert tuple(sorted(set(ans)))==ans and all(0<x<m for x in ans)
            sizes.append(first)
    assert sizes[0]>=sizes[1]
    try:
        result = tuple(stream(source,m,s))
    except ValueError:
        assert ans is None
    else:
        assert result==ans


n = 0
for m in range(1,8):
    for flags in product((0,1),repeat=m):
        for s in range(1,m+1):
            exhaustive([(r,0) for r,f in enumerate(flags) if f],m,s)
            n += 1
rng = Random(31250)
for _ in range(400):
    m = rng.randint(1,8)
    exhaustive([(rng.randrange(m),rng.randrange(3)) for _ in range(rng.randrange(12))],
               m,rng.randint(1,m))
    n += 1
for bad in [([],0,0),([],8,9),([(-1,0)],2,1),([(2,0)],2,1),([],2,True)]:
    for fn in [paired,separate]:
        try:
            fn(*bad)
        except ValueError:
            continue
        raise AssertionError('Invalid range accepted')
# A billion possible amplitudes, with only a few required splits.
M = 2**32-1
large = [(10**9,1),(3*10**9,1)]
assert paired(large,M,10**9)==(10**9,2*10**9,3*10**9)
assert separate(large,M,10**9)==(2*10**9,)
print('PASS',n,'grids across both pulse conditions, invalid inputs and billion-step example')
from itertools import islice
for _ in range(300):
    m = rng.randint(40,300)
    s = rng.randint(1,m)
    rows = [(r,key) for key in range(5) for r in rng.sample(range(m),rng.randrange(21))]
    assert tuple(stream(rows,m,s))==separate(rows,m,s)
assert tuple(stream(large,M,10**9))==(2*10**9,)
# The answer itself may be huge. Verify a prefix without storing the rest.
dense = [(10**9,0),(10**9+1,0)]
assert list(islice(stream(dense,M,10**9),32))==list(range(1,33))
print('PASS streaming against direct sweep on 300 larger grids and dense prefix')
