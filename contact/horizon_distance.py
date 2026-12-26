"""Shortest distinguishing continuations on pairs of adjacent-state edges."""
from collections import deque


def full_horizon(table):
    n = len(table)-1
    # Edge n is the absorbing collapsed state.
    outputs = [table[i+1]-table[i] for i in range(n)]+[0]
    if len(set(outputs))==1:
        return 0
    def predecessors(edge,d):
        if edge==n:
            return (n,0 if d<0 else n-1)
        if 0<=edge-d<n:
            return (edge-d,)
        return ()
    queue = deque()
    dist = {}
    for i in range(n):
        for j in range(i+1,n+1):
            if outputs[i]!=outputs[j]:
                dist[i,j] = 0
                queue.append((i,j))
    while queue:
        i,j = queue.popleft()
        for d in (-1,1):
            for a in predecessors(i,d):
                for b in predecessors(j,d):
                    pair = (a,b) if a<b else (b,a)
                    if pair not in dist:
                        dist[pair] = dist[i,j]+1
                        queue.append(pair)
    assert len(dist)==n*(n+1)//2
    return max(dist.values())
