"""Matched-cost comparisons of time and physical-schedule partitions."""
from collections import Counter
from itertools import product
import numpy as np
from rank_time import panels
from rank_bit import L,U
from rank_budget import partition,data_for
from rank_count import positions
from ring_ranks import compact,smallest
from rank_frontier_check import conflict
from rank_bit_check import upper_bound
from rank_budget_check import reject


def trace(raw):
    box,events = partition(raw,L,U)
    group = np.array([3*(i//96)+(i%6)//2 for i in range(480)])
    state = np.zeros((480,480),dtype=np.uint64)
    for p in range(64):
        x,y = box[0,:,p],box[1,:,p]
        state |= np.uint64(1<<p)*((x[:,0,None]>y[:,1])|(x[:,1,None]<y[:,0]))
    records = {(i,j):{} for i,j in product(range(15),repeat=2)}
    sites = [np.flatnonzero(group==i) for i in range(15)]
    def collect(line,g,h,i):
        for t,idx in enumerate(sites):
            pair = (t,group[i]) if h else (group[i],t)
            data = records[pair]
            values,where = np.unique(line[idx],return_index=True)
            for m,k in zip(values,where,strict=True):
                if int(m) not in data:
                    j = int(idx[k])
                    data[int(m)] = (g,j,i) if h else (g,i,j)
    for i in range(480):
        collect(state[i],L,0,i)
    for g,updates in sorted(events.items()):
        touched = set()
        for (h,i,p,k),v in updates:
            box[h,i,p,k] = v
            touched.add((h,i,p))
        for h,i,p in touched:
            line = state[:,i] if h else state[i]
            a,b = box[h,i,p]
            other = box[1-h,:,p]
            bit = np.uint64(1<<p)
            line[:] = (line&~bit)|(((a>other[:,1])|(b<other[:,0]))*bit)
        for h,i in sorted({(h,i) for h,i,p in touched}):
            collect(state[:,i] if h else state[i],g,h,i)
    return records


def choices(raw,groups,t,s):
    def label(g):
        return (g//3==t,g%3==s)
    selected = {}
    counts = Counter()
    for (a,b),data in groups.items():
        if label(a)==label(b):
            counts[label(a)] += 32**2
            selected.update(data)
    idx = np.arange(480)
    time,step = idx//96,(idx//2)%3
    allowed = (np.equal.outer(time==t,time==t)&np.equal.outer(step==s,step==s))
    n = int(allowed.sum())
    assert n==sum(counts.values())
    assert n=={(True,False):156672,(False,True):128000,(True,True):87040}[t>=0,s>=0]
    flags = [counts[x] for x in product((False,True),repeat=2)]
    minimal = set()
    for m in sorted(selected,key=lambda x:(x.bit_count(),x)):
        if any(r&m==r for r in minimal):
            continue
        g,i,j = selected[m]
        assert allowed[i,j] and L<=g<=U
        assert conflict(raw[0,i],raw[1,j],g)==m
        minimal.add(m)
    if 0 in minimal:
        print(t,s,n,*flags,'impossible',*selected[0])
        return 65
    ids = smallest(compact(positions(m) for m in minimal))
    assert reject(minimal,len(ids)-1)
    upper_bound(raw,ids,allowed)
    print(t,s,n,*flags,len(ids),len(ids)+1,*ids)
    return len(ids)


def main():
    raw = data_for(panels())
    groups = trace(raw)
    print('time schedule total FF FT TF TT minimum padded first_or_failure')
    solved = {}
    for name,times,steps in [('time',range(5),[-1]),('schedule',[-1],range(3)),
                             ('both',range(5),range(3))]:
        hist = Counter()
        for t,s in product(times,steps):
            value = choices(raw,groups,t,s)
            if name=='both':
                assert value<=min(solved[t,-1],solved[-1,s])
            solved[t,s] = value
            hist[value] += 1
        print('summary',name,*[f'{v}:{hist[v]}' for v in sorted(hist)])
    assert [solved[4,-1],solved[-1,2],solved[4,2]]==[12,9,8]


if __name__=='__main__':
    main()
