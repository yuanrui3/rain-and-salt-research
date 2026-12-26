"""Feasible-block DP from inverse center intervals, without the greedy reach code."""
from collections import Counter


def windows(path,branch,r):
    """Leftmost compatible center for each right edge of a block."""
    live = Counter()
    left = 0
    out = [0]
    for changes in path:
        live.update(k for b,k in changes if b==branch)
        while len(live)>r:
            for b,k in path[left]:
                if b==branch:
                    live[k] -= 1
                    if not live[k]:
                        del live[k]
            left += 1
        out.append(left)
    return out


def endpoints(path,branches,r,common):
    m = len(path)
    left = [windows(path,b,r) for b in branches]
    right = [[m-x for x in reversed(windows(path[::-1],b,r))] for b in branches]
    def feasible(i,k):
        if common:
            return max(arr[k] for arr in left)<=min(arr[i] for arr in right)
        return all(l[k]<=u[i] for l,u in zip(left,right,strict=True))
    j = 0
    ends = []
    for i in range(m+1):
        j = max(i,j)
        assert feasible(i,j)
        while j<m and feasible(i,j+1):
            j += 1
        ends.append(j)
    return ends


def minimum(ends):
    # Any cover must use a block covering the first outstanding index.
    # Enumerate its possible right endpoints, allowing overlap by truncation.
    cost = [0]*(len(ends)+1)
    for i in reversed(range(len(ends))):
        cost[i] = 1+min(cost[i+1:ends[i]+2])
    return cost[0]


def distance(path,i,j,b):
    return len({k for row in path[min(i,j):max(i,j)] for branch,k in row if branch==b})


def verify(path,branches,r,common,blocks,selected):
    ends = endpoints(path,branches,r,common)
    assert minimum(ends)==len(blocks)
    cursor = 0
    for i,centers,j in blocks:
        assert i==cursor and j==ends[i]
        if common:
            assert len(set(centers))==1
        for c,b in zip(centers,branches,strict=True):
            assert 0<=c<=len(path)
            assert max(distance(path,i,c,b),distance(path,j,c,b))<=r
        cursor = j+1
    assert cursor==len(path)+1
    assert selected[0]==0 and len(selected)<=len(blocks)
    def far(i,j):
        return max(distance(path,i,j,b) for b in branches)>2*r
    for i,j in zip(selected,selected[1:]):
        assert i<j<=len(path) and far(i,j) and not far(i,j-1)
    assert not far(selected[-1],len(path))
