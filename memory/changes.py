"""Fewest changing histories among stable-order partitions of arrival readings."""
import numpy as np
from stable import validate


def partition(nights,budgets):
    validate(nights)
    if any(k is not None and (type(k)!=int or k<0) for k in budgets):
        raise ValueError('cut budget')
    ordered = sorted({v for pair in nights for h in pair for v in h})
    ranks = {x:i for i,x in enumerate(ordered)}
    m = len(ordered)
    # stop[j] is the smallest legal start of a cell ending before j.
    stop = np.zeros(m+1,dtype=int)
    finish = [[] for _ in range(m)]
    for pair in nights:
        for h in pair:
            lo,hi = sorted(map(ranks.get,h))
            finish[hi].append(lo)
        for a,b in zip(*pair,strict=True):
            lo,hi = sorted((ranks[a],ranks[b]))
            stop[hi+1] = max(stop[hi+1],lo+1)
    stop = np.maximum.accumulate(stop)
    cap = min(m,max((k+1 for k in budgets if k is not None),default=0))
    back = np.full((cap+1,m+1),-1,dtype=int)
    val = np.full_like(back,-1)
    val[0,0] = 0
    # Unrestricted objective packs the tie break into the remainder.
    base = m+1
    free = np.full(m+1,-1,dtype=int)
    free[0] = m
    link = np.full(m+1,-1,dtype=int)
    reward = np.zeros(m,dtype=int)
    for j in range(1,m+1):
        for lo in finish[j-1]:
            reward[:lo+1] += 1
        s = stop[j]
        if s>=j:
            continue
        points = reward[s:j]
        prior = free[s:j]
        choices = np.where(prior>=0,prior+base*points-1,-1)
        pos = choices.argmax()
        free[j],link[j] = choices[pos],s+pos
        if cap:
            prior = val[:cap,s:j]
            choices = np.where(prior>=0,prior+points,-1)
            pos = choices.argmax(axis=1)
            val[1:,j] = choices[np.arange(cap),pos]
            back[1:,j] = s+pos
    out = {}
    for k in budgets:
        j,path = m,[]
        if k is None:
            score = free[m]//base
        else:
            cells = val[:k+2,m].argmax()
            score = val[cells,m]
        if score<0:
            out[k] = None
            continue
        while j:
            if k is None:
                i = link[j]
            else:
                i = back[cells,j]
                cells -= 1
            assert 0<=i<j
            if i:
                path.append(int(i))
            j = i
        out[k] = int(2*len(nights)-score),tuple(reversed(path))
    return out
