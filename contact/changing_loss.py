"""Erasure at a location that may change on every known visit."""
from itertools import combinations,product
from pathlib import Path
import numpy as np
from transfer_panel import make,INTERVALS,S,symbols
from passive import good,UP,WEIGHTS

PHASES=(100,101,102,103)


def baseline(root):
    tables={}
    for seed,n in zip(PHASES,(9,39,48,0)):
        rows,_=make(root,seed)
        ok=np.logical_and.reduce([good(rows,a,b) for a,b in INTERVALS])
        assert ok.sum()==n and (seed!=100 or ok[UP])
        tables[seed]=rows
    return tables


def panels(rows):
    active=np.arange(65536,dtype=np.int32)
    constraints=set()
    for a,b in INTERVALS:
        for p,q in combinations(symbols(rows,a,b),2):
            masks=tuple(sum(1<<i for i in range(16) if p[i][t]!=q[i][t]) for t in range(3))
            constraints.add(tuple(sorted(set(masks))))
    for masks in sorted(constraints,key=lambda ms:sum(m.bit_count() for m in ms)):
        active=active[np.logical_or.reduce([WEIGHTS[active&m]>=2 for m in masks])]
        if not len(active):
            break
    return set(map(int,active))


def summary(ids):
    six=sum(s.bit_count()==6 for s in ids)
    if not ids:
        return six,None,0,None
    size=min(map(int.bit_count,ids))
    finalists=[tuple(i for i in range(16) if w>>i&1) for w in ids if w.bit_count()==size]
    return six,size,len(finalists),min(finalists)


def worst(rows):
    records=[]
    for start in (-2,-1,0):
        words=symbols(rows,-start,start+2)
        for missing in product(S,repeat=3):
            seen={}
            for d,w in enumerate(words,-16):
                key=tuple(w[j][t] for t,m in enumerate(missing) for j in S if j!=m)
                seen.setdefault(key,[]).append(d)
            collision=min((tuple(g[:2]) for g in seen.values() if len(g)>1),default=None)
            records.append((len(seen),start,missing,collision))
    return min(records)


def path(start):
    return {-2:(0,-1,-2),-1:(0,-1,0,1),0:(0,1,2)}[start]


def study(root):
    tables=baseline(root)
    joint=None
    for seed,rows in tables.items():
        options=panels(rows)
        joint=options if joint is None else joint&options
        w=worst(rows)
        assert (sum(1<<j for j in S) in options)==(w[0]==33)
        yield seed,summary(options),w
    yield 'All',summary(joint),None


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    for row in study(Path(__file__).resolve().parents[1]):
        print(row)
