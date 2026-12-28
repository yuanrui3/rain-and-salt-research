"""Minimum common raw record given a fixed metadata partition."""
from fractions import Fraction as F
import numpy as np
from rank_time import panels
from rank_budget import partition,data_for,all_best
from rank_count import mask,positions
from ring_ranks import compact

L,U = F(999,1000),F(1001,1000)
RULES = ('none','time_bit','schedule_bit','both','time','schedule')
WIDTHS = (0,1,1,2,3,2)


def label(i):
    time,schedule = i//96,i%6//2
    a,b = int(time==4),int(schedule==2)
    return (0,a,b,2*a+b,time,schedule)


def toys():
    ids = [label(i) for i in (0,1,4,384,388)]
    assert len({x[3] for x in ids})==4
    assert sum(x[2]==1 and x[1]==0 for x in ids)==1
    assert ids[0][1]==ids[2][1] and ids[0][2]==ids[3][2]
    assert ids[0][3]!=ids[2][3] and ids[0][3]!=ids[3][3]
    fake = np.array([[1,0],[2,3]])
    key = np.array([label(i)[1] for i in (0,384)])
    assert 0 in fake and 0 not in fake[key[:,None]==key]


def trace(raw):
    box,events = partition(raw,L,U)
    labels = np.array([label(i) for i in range(480)])
    selected = [v[:,None]==v for v in labels.T]
    state = np.zeros((480,480),dtype=np.uint64)
    for p in range(64):
        x,y = box[0,:,p],box[1,:,p]
        state |= np.uint64(1<<p)*((x[:,0,None]>y[:,1])|(x[:,1,None]<y[:,0]))
    records = [{} for _ in RULES]
    def collect(row,g,h=None,i=None):
        for keep,data in zip(selected,records,strict=True):
            allowed = keep.ravel() if i is None else keep[i]
            idx = np.flatnonzero(allowed)
            if not len(idx):
                continue
            values,where = np.unique(row[idx],return_index=True)
            for v,pos in zip(values,where,strict=True):
                v = int(v)
                if v in data:
                    continue
                j = int(idx[pos])
                indices = divmod(j,480) if i is None else ((j,i) if h else (i,j))
                data[v] = g,*indices
    collect(state.ravel(),L)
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
    return records,[int(k.sum()) for k in selected]


def main():
    toys()
    records,counts = trace(data_for(panels()))
    for a,b in [(1,0),(2,0),(3,1),(3,2),(4,1),(5,2)]:
        assert records[a].keys()<=records[b].keys()
    print('rule pairs positions optima bits padded_bytes first')
    for name,width,conflicts,n in zip(RULES,WIDTHS,records,counts,strict=True):
        if 0 in conflicts:
            print(name,n,'impossible',*conflicts[0])
            continue
        rows = compact(positions(v) for v in conflicts)
        choices = all_best(rows)
        for z in choices:
            selected = mask(z)
            assert all(selected&m for m in conflicts)
        first = min(choices)
        cost = len(first)*8+width
        print(name,n,len(first),len(choices),cost,(cost+7)//8,*first)


if __name__=='__main__':
    main()
