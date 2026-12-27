"""Saturate a column residual using balanced signs, including uncertain cells."""
from collections import deque
from fractions import Fraction as F
import numpy as np
from calibrate import controls
from cells import envelopes
from cov_limit import fit


def solve(forced,reverse):
    n = len(forced)
    remaining = np.where(forced==1,1,0)
    r = n//2-remaining.sum(axis=1)
    c = n//2-remaining.sum(axis=0)
    if min(r)<0 or min(c)<0:
        raise ValueError('forced positives exceed capacity')
    root,end = 2*n,2*n+1
    graph = [[] for _ in range(end+1)]
    def add(i,j,k):
        a = [j,int(k),None]
        b = [i,0,a]
        a[2] = b
        graph[i].append(a)
        graph[j].append(b)
        return a
    cells = []
    for i in range(n):
        add(root,i,r[i])
        add(n+i,end,c[i])
        center = n-1-i if reverse else i
        for j in sorted(range(n),key=lambda x:abs(x-center)):
            if not forced[i,j]:
                cells.append((i,j,add(i,n+j,1)))
    total = 0
    while True:
        level = {root:0}
        q = deque([root])
        while q:
            u = q.popleft()
            for v,cap,_ in graph[u]:
                if cap and v not in level:
                    level[v] = level[u]+1
                    q.append(v)
        if end not in level:
            break
        pos = [0]*len(graph)
        def push(u,limit):
            if u==end:
                return limit
            while pos[u]<len(graph[u]):
                e = graph[u][pos[u]]
                v,cap,back = e
                if cap and level.get(v)==level[u]+1:
                    got = push(v,min(cap,limit))
                    if got:
                        e[1] -= got
                        back[1] += got
                        return got
                pos[u] += 1
            return 0
        while (k:=push(root,n)):
            total += k
    for i,j,edge in cells:
        remaining[i,j] = 1-edge[1]
    return 2*remaining-1,int(sum(r))-total,set(level)


def report(check=None):
    fields,_,_ = controls()
    for m in (64,128):
        n = 2*m
        low,high = map(np.asarray,envelopes(fields,m,-1))
        _,_,cols = fit(low,high)['column']
        forced = np.where(cols==0,high,low-1)
        certain = np.where(cols==0,low,1-high)
        demand = (forced==1).sum(axis=0)
        excess = np.maximum(demand-m,0)
        removed = int(excess.sum())
        print(n,'original demand',int(demand.sum()),'cut',int(np.minimum(demand,m).sum()),
              'excess',removed,'columns',*np.nonzero(excess)[0])
        relaxed = forced.copy()
        for j in np.nonzero(excess)[0]:
            choices = np.nonzero((forced[:,j]==1)&(certain[:,j]==0))[0]
            if len(choices)<excess[j]:
                raise ValueError('too few uncertain cells')
            relaxed[choices[:excess[j]],j] = 0
        trials = [solve(relaxed,b) for b in (False,True)]
        axis = np.arange(n)*2+1-n
        moments = [int(axis@s@axis) if not d else None for s,d,_ in trials]
        a,b = moments
        weight = None
        if None not in moments and a*b<=0:
            weight = F(b,b-a) if a!=b else F(1)
        print(n,'bounds',F(int(certain.sum())-removed,n*n),F(int(abs(forced).sum()),n*n),'gap',F(2*removed,n*n))
        print('deficits',*(d for _,d,_ in trials),'moments',a,b,'weight',weight)
        if check:
            check(fields,m,cols,trials,moments,weight,relaxed)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
