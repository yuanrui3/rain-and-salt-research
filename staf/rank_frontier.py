"""Ordered birth of constraints for a closed interval centered on gain one."""
from fractions import Fraction as F
from collections import defaultdict
import numpy as np
from rank_budget import partition,data_for
from rank_time import panels
from rank_count import positions,mask
from ring_ranks import smallest,compact

R = F(1,1000)


def groups(events):
    by = defaultdict(list)
    for g,changes in events.items():
        by[abs(g-1),g<=1].extend(changes)
    return sorted(by.items())


def births(raw):
    low,events = partition(raw,1-R,1+R)
    for g in sorted(events):
        if g<=1:
            for idx,v in events[g]:
                low[idx] = v
    n = raw.shape[1]
    matrices = [np.zeros((n,n),dtype=np.uint64)]
    for p in range(64):
        x,y = low[0,:,p],low[1,:,p]
        bad = (x[:,0,None]>y[:,1])|(y[:,0]>x[:,1,None])
        matrices[0] |= np.uint64(1<<p)*bad
    matrices.append(matrices[0].copy())
    boxes = [low.copy(),low]
    birth = {}
    def insert(values,origin,key):
        unique,indices = np.unique(values,return_index=True)
        for v,j in zip(unique,indices,strict=True):
            if int(v) not in birth:
                birth[int(v)] = key,origin(int(j))
    insert(matrices[0].ravel(),lambda k:divmod(k,n),(F(0),False))
    for key,changes in groups(events):
        d,down = key
        table = matrices[int(down)]
        box = boxes[int(down)]
        touched = set()
        for (h,i,p,k),v in changes:
            box[h,i,p,k] = v-int(down)
            touched.add((h,i,p))
        for h,i,p in touched:
            line = table[:,i] if h else table[i]
            a,b = box[h,i,p]
            other = box[1-h,:,p]
            bit = np.uint64(1<<p)
            line[:] = (line&~bit)|(((a>other[:,1])|(b<other[:,0]))*bit)
        for h,i in sorted({(h,i) for h,i,p in touched}):
            insert(table[:,i] if h else table[i],lambda j:(j,i) if h else (i,j),key)
    return birth,sorted(set(events)|{1-R,1+R})


def frontier(birth):
    additions = defaultdict(list)
    for m,(key,witness) in birth.items():
        additions[key].append(m)
    rows = ()
    result = []
    chosen = None
    for key,entries in sorted(additions.items()):
        if 0 in entries:
            result.append((key,None))
            break
        fresh = [positions(v) for v in entries]
        if all(any(r<=set(f) for r in rows) for f in fresh):
            continue
        rows = compact([*rows,*fresh])
        if chosen is None or any(not m&mask(chosen) for m in entries):
            candidate = smallest(rows)
            if chosen is None or len(candidate)>len(chosen):
                result.append((key,candidate))
            else:
                assert len(candidate)==len(chosen)
                result[-1] = result[-1][0],candidate
            chosen = candidate
    return result


def toys():
    d = F(1,2000)
    assert [k for k,v in groups({1-d:[1],1+d:[2]})]==[(d,False),(d,True)]
    sample = {1:((F(0),False),None),2:((d,False),None),0:((d,True),None)}
    assert frontier(sample)==[((F(0),False),(0,)),((d,False),(0,1)),((d,True),None)]


def main():
    toys()
    birth,_ = births(data_for(panels()))
    cuts = frontier(birth)
    print('radius ppm starts size last_valid_selection_in_this_region')
    for (d,down),choice in cuts:
        print(d,f'{float(d*10**6):.9f}','after' if down else 'at',
              len(choice) if choice is not None else 'impossible',*(choice or ()))
    for ppm,prior in zip((0,100,500,1000),(7,8,10,None)):
        active = [x for k,x in cuts if k<=(F(ppm,10**6),False)][-1]
        assert (len(active) if active else None)==prior


if __name__=='__main__':
    main()
