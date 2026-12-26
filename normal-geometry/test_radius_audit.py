from itertools import product,combinations
from radius import cover,packing
from radius_audit import verify,right_edges


def exhaustive(rows,r):
    ids = range(len(rows)+1)
    balls = [{k for k in ids if len(set().union(*rows[min(i,k):max(i,k)]))<=r} for i in ids]
    for m in range(1,len(ids)+1):
        if any(len(set.union(*subset))==len(ids) for subset in combinations(balls,m)):
            return m


count = 0
for n in range(6):
    for rows in product(({0},{1},{0,1}),repeat=n):
        for r in (0,1,2):
            blocks = cover(rows,r)
            verify(rows,r,blocks,packing(rows,r))
            assert len(blocks)==exhaustive(rows,r)
            count += 1
assert right_edges([{0,1},{1},{1},{2}],1)==[0,3,3,4,4]
for blocks,pack in [([(0,0,1)],[0]), ([(0,1,1)],[0,1])]:
    try:
        verify([{0}],1,blocks,pack)
    except AssertionError:
        continue
    raise AssertionError('Corrupted certificate accepted')
print(count,'invented path-radius cases verified against exhaustive center subsets')
