"""Greedy covers for several monotone chains sharing a heat index."""


def reach(path,start,branches,r):
    seen = {b:set() for b in branches}
    j = start
    while j<len(path):
        for b,k in path[j]:
            if b in seen:
                seen[b].add(k)
        if any(len(s)>r for s in seen.values()):
            break
        j += 1
    return j


def greedy(path,branches,r,common):
    assert branches and r>=0
    left = 0
    blocks = []
    while left<=len(path):
        centers = [reach(path,left,[b],r) for b in branches]
        if common:
            centers = [min(centers)]*len(branches)
        right = min(reach(path,c,[b],r) for b,c in zip(branches,centers,strict=True))
        blocks.append((left,tuple(centers),right))
        left = right+1
    return blocks


def packing(path,branches,r):
    picked = []
    i = 0
    while i<=len(path):
        picked.append(i)
        i = reach(path,i,branches,2*r)+1
    return picked
