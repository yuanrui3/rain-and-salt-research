"""Recover a shift with or without a persistent phase label."""
from itertools import combinations
from pathlib import Path
import numpy as np
from changing_loss import baseline,path,summary,WEIGHTS
import transfer_panel

ROOT = Path(transfer_panel.__file__).resolve().parents[1]
FIRST = (0,1,2,3,4,5,9,13,15)
TASKS = ('known','shift','joint')


def groups(tables):
    out = [[],[],[]]
    codes = {(s,d):np.diff(np.array(rows)[:,125+d:131+d],axis=1).T
             for s,rows in tables.items() for d in range(-16,17)}
    weights = 1<<np.arange(16)
    for a,b in combinations(codes,2):
        k = 0 if a[0]==b[0] else 1 if a[1]!=b[1] else 2
        masks = (codes[a]!=codes[b])@weights
        for j in range(3):
            out[k].append((j-2,a,b,tuple(map(int,masks[j:j+3]))))
    return out


def eliminate(active,records):
    constraints = {tuple(sorted(set(m))) for _,_,_,m in records}
    for masks in sorted(constraints,key=lambda q:sum(m.bit_count() for m in q)):
        if len(active)==0:
            break
        active = active[np.logical_or.reduce([WEIGHTS[active&m]>=2 for m in masks])]
    return active


def collisions(records,sites):
    mask = sum(1<<i for i in sites)
    bad = [(s,a,b,m) for s,a,b,m in records if all((u&mask).bit_count()<2 for u in m)]
    if not bad:
        return 0,None
    s,a,b,m = min(bad)
    walk = path(s)
    missing = tuple(next((i for i in sites if m[z-s]>>i&1),sites[0]) for z in walk)
    return len({(x,y) for _,x,y,_ in bad}),(a,b,walk,missing)


def study():
    active = np.arange(65536,dtype=np.int32)
    history = []
    originals = set()
    for k,records in enumerate(groups(baseline(ROOT))):
        history.extend(records)
        active = eliminate(active,records)
        valid = set(map(int,active))
        _,size,n,first = summary(valid)
        if k==0:
            assert (len(valid),size,n,first)==(4944,9,111,FIRST)
            originals = {m for m in valid if m.bit_count()==9}
        old = collisions(history,FIRST)
        full = collisions(history,tuple(range(16)))
        assert bool(valid)==(full[0]==0)
        print(TASKS[k],len(valid),size,n,first,len(valid&originals),old,full)
        yield valid,old,full


def witness(results):
    lost = results[0][0]-results[1][0]
    panel = min(tuple(i for i in range(16) if w>>i&1) for w in lost if w.bit_count()==9)
    tables = baseline(ROOT)
    same,different,_ = groups(tables)
    assert collisions(same,panel)==(0,None)
    count,(a,b,walk,missing) = collisions(same+different,panel)
    print('lost',panel,count,a,b,walk,missing)
    readings = []
    for z,drop in zip(walk,missing,strict=True):
        def project(phase,d):
            return tuple(tables[phase][i][128+d+z]-tables[phase][i][127+d+z]
                         for i in panel if i!=drop)
        left,right = project(*a),project(*b)
        assert left==right
        print(z,drop,left,right)
        readings.append(left)
    return panel,count,a,b,walk,missing,readings


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    witness(list(study()))
