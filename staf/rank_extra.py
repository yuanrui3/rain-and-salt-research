"""Certify failure of every seven-byte binary design and test one-byte repairs."""
from collections import Counter
from itertools import combinations
import numpy as np
from rank_gain_check import byte,L,U
from rank_graph import context,SEVEN
from rank_family import reduce_rows,independent
from rank_unknown import propagate,sweep
from rank_group import trace
from rank_budget import data_for
from rank_time import panels
from ring_unlabelled import color


def odd(edges):
    paths = {}
    for i in range(15):
        if i in paths:
            continue
        paths[i] = [i]
        queue = [i]
        while queue:
            a = queue.pop(0)
            for b in range(15):
                if (min(a,b),max(a,b)) not in edges:
                    continue
                if b not in paths:
                    paths[b] = paths[a]+[b]
                    queue.append(b)
                elif len(paths[b])%2==len(paths[a])%2:
                    u,v = paths[a],paths[b]
                    k = max(j for j in range(min(len(u),len(v))) if u[j]==v[j])
                    return u[k:]+v[k:][::-1]
    return []


def main():
    assert odd({(2,2)})==[2,2]
    assert not odd({(0,1),(1,2),(2,3),(0,3)})
    assert len(odd({(0,1),(1,2),(2,3),(3,4),(0,4)}))==6
    raw = data_for(panels())
    groups = trace(raw)
    designs = independent(reduce_rows(set().union(*(groups[i,i] for i in range(15)))))
    assert len(designs)==58
    flag = np.array([i%6<2 for i in range(480)])
    same = np.equal.outer(flag,flag)
    rows = reduce_rows(set().union(*(v for (a,b),v in groups.items() if (a%3==0)==(b%3==0))))
    originals = independent(rows)
    assert len(originals)==3 and originals<=designs and SEVEN in originals
    cells = []
    for p in range(64):
        lo = np.array([[byte(x*L) for x in row] for row in raw[:,:,p,0]])
        hi = np.array([[byte(x*U) for x in row] for row in raw[:,:,p,1]])
        cells.append((lo[0,:,None]<=hi[1])&(lo[1]<=hi[0,:,None]))

    def candidates(ids):
        match = np.ones_like(same)
        for p in ids:
            match &= cells[p]
        return match

    counts = Counter()
    for ids in sorted(designs):
        pairs = np.argwhere(candidates(ids))
        evidence = {}
        for i,j in pairs:
            key = tuple(sorted((context(i),context(j))))
            if key in evidence:
                continue
            x,y = raw[0,i,list(ids)],raw[1,j,list(ids)]
            w = propagate(x,y)
            if w:
                evidence[key] = x,y,w
        cycle = odd(evidence)
        assert cycle and len(cycle)%2==0 and cycle[0]==cycle[-1]
        assert len(set(cycle[:-1]))==len(cycle)-1
        counts[len(cycle)-1] += 1
        for a,b in zip(cycle,cycle[1:]):
            x,y,(g,h) = evidence[min(a,b),max(a,b)]
            assert sweep(x,y) and L<=g<=U and L<=h<=U
            for (u,v),(r,s) in zip(x,y,strict=True):
                assert max(byte(g*u),byte(h*r))<=min(byte(g*v),byte(h*s))
        if ids==SEVEN:
            n,labels,clique = color(15,evidence)
            assert clique and len(clique)==n
            assert all(k in evidence for k in combinations(clique,2))
            for i,j in pairs:
                if labels[context(i)]==labels[context(j)]:
                    assert not sweep(raw[0,i,list(ids)],raw[1,j,list(ids)])
            bits = 56+(n-1).bit_length()
            print('colors',n,*labels,'clique',*clique,'bits',bits,'padded',(bits+7)//8)
    print('odd_lengths',*[f'{k}:{v}' for k,v in sorted(counts.items())])
    repairs = set()
    for ids in sorted(originals):
        good = []
        for p in sorted(set(range(64))-set(ids)):
            ext = tuple(sorted(ids+(p,)))
            ok = True
            for i,j in np.argwhere(candidates(ext)&same):
                x,y = raw[0,i,list(ext)],raw[1,j,list(ext)]
                feasible = propagate(x,y) is not None
                assert feasible==sweep(x,y)
                if feasible:
                    ok = False
                    break
            if ok:
                good.append(p)
                repairs.add(ext)
        print('base',*ids,'count',len(good),'extras',*good)
    print('distinct',len(repairs),'first',*(min(repairs) if repairs else ['none']))


if __name__=='__main__':
    main()
