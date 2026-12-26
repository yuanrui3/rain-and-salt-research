"""Enumerate closed-ball intersections with half-open code cells."""
from fractions import Fraction as F
from itertools import product
from radius_bound import contrast, range_at, shared


def reachable(x,r,table):
    n = len(table)-1
    for k,v in enumerate(table):
        left = max(F(0),x-r,F(2*k-1,2*n))
        right = min(F(1),x+r)
        if left <= right and left < F(2*k+1,2*n):
            yield v


a,b = (4,-3,9,0),(1,8,2)
grid = [F(i,12) for i in range(13)]
count = 0
for x,y,r in product(grid,grid,grid):
    p = tuple(reachable(x,r,a))
    q = tuple(reachable(y,r,b))
    brute = max(abs(u-v+w-z) for u,v,w,z in product(p,p,q,q))
    assert contrast((x,y),r,(a,b)) == brute
    count += 1
assert range_at(F(3,4),F(1,4),[0,1]) == 0
assert range_at(F(1,4),F(1,4),[0,1]) == 1
assert range_at(F(1,2),0,[0,1]) == 0
assert range_at(F(1,2),F(1,10**15),[0,1]) == 1
print(count,'cases and four endpoint checks passed')


def common_values(x,y,r,a,b):
    # Intersect preimages of the two codes. Clipping extends the outer cells.
    for i,j in product(range(len(a)),range(len(b))):
        lower = [-r]
        upper = []
        for anchor,t,k in ((x,a,i),(y,b,j)):
            n = len(t)-1
            if k:
                lower.append(F(2*k-1,2*n)-anchor)
            if k < n:
                upper.append(F(2*k+1,2*n)-anchor)
        if max(lower) <= r and all(max(lower) < h for h in upper):
            yield a[i]-b[j]


for x,y,r in product(grid,grid,grid):
    values = tuple(common_values(x,y,r,a,b))
    exact = shared((x,y),r,(a,b))
    assert exact == max(abs(u-v) for u,v in product(values,repeat=2))
    assert exact <= contrast((x,y),r,(a,b))
same = ((0,1),(0,1))
assert shared((F(1,2),F(1,2)),1,same) == 0
assert shared((F(1,4),F(3,4)),F(1,4),same) == 1
assert shared((0,1),2,same) == 1
print(count,'shared-offset cases and three controls passed')
