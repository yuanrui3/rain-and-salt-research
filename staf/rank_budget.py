"""Fixed registered record size over complete intervals of common gain."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import numpy as np
from rank_time import panels,TIMES
from rank_repair import masks
from rank_sweep import options
from rank_count import mask,positions
from ring_ranks import compact,smallest
from ring_matching import realize

PPM = (0,100,500,1000)


def data_for(bank):
    # Candidate index = time index * 96 + surface index * 6 + schedule/material.
    return np.array([[[r[-1][p][1] for p in range(64)]
                      for t in TIMES for r in bank[t][h]] for h in range(2)],dtype=object)


def rounded(x):
    assert 0<x<1
    return int(255*x+F(1,2))


def partition(raw,lo,hi):
    start = np.empty(raw.shape,dtype=np.int16)
    events = defaultdict(list)
    for idx in np.ndindex(raw.shape):
        x = raw[idx]
        a,b = rounded(x*lo),rounded(x*hi)
        start[idx] = a
        for v in range(a+1,b+1):
            g = F(2*v-1,510)/x
            assert lo<g<=hi
            events[g].append((idx,v))
    return start,events


def full_witness(raw,g,i,j):
    result = []
    for x,y in zip(raw[0,i],raw[1,j],strict=True):
        v = max(rounded(x[0]*g),rounded(y[0]*g))
        for a,b in (x,y):
            realize(v,(g*a,g*b))
        result.append(v)
    return result


def collect(raw,ppm):
    radius = F(ppm,10**6)
    left,right = 1-radius,1+radius
    box,events = partition(raw,left,right)
    n = raw.shape[1]
    states = np.zeros((n,n),dtype=np.uint64)
    for p in range(64):
        a,b = box[0,:,p],box[1,:,p]
        bad = (a[:,0,None]>b[:,1])|(a[:,1,None]<b[:,0])
        states |= bad*np.uint64(1<<p)
    clauses = set(map(int,np.unique(states)))
    first = None
    if 0 in clauses:
        i,j = map(int,np.argwhere(states==0)[0])
        first = left,i,j
    for g,updates in sorted(events.items()):
        touched = set()
        for (h,i,p,k),v in updates:
            box[h,i,p,k] = v
            touched.add((h,i,p))
        # Finish *all* updates before retaining a row or column.
        for h,i,p in touched:
            line = states[i] if h==0 else states[:,i]
            a,b = box[h,i,p]
            other = box[1-h,:,p]
            bad = (a>other[:,1])|(b<other[:,0])
            bit = np.uint64(1<<p)
            line[:] = (line&~bit)|(bad*bit)
        for h,i in sorted({(h,i) for h,i,p in touched}):
            line = states[i] if h==0 else states[:,i]
            clauses.update(map(int,np.unique(line)))
        if first is None and 0 in clauses:
            i,j = map(int,np.argwhere(states==0)[0])
            first = g,i,j
    return clauses,first,len(events)


def all_best(rows):
    best = smallest(rows)
    answers = set()
    def descend(todo,picked,forbidden):
        if not todo:
            assert len(picked)==len(best)
            answers.add(tuple(sorted(picked)))
            return
        if len(picked)==len(best):
            return
        for x in sorted(todo[0]-forbidden):
            descend(tuple(r for r in todo if x not in r),picked+(x,),forbidden)
            forbidden = forbidden|{x}
    descend(rows,(),set())
    assert best==min(answers)
    return answers


def toy():
    g = F(1001,1000)
    # Cell 60 starts half way through the band on one side and ends
    # three quarters through it on the other, with no match at either end.
    def slope(v,bound):
        return F(2*v-1,510)/bound
    for l,r,expected in [(F(1),F(4001,4000),F(1)),(g,F(1002,1000),g)]:
        a,b = slope(60,l),slope(61,r)
        raw = np.array([[[[s,s]]*64] for s in (a,b)],dtype=object)
        rows,first,_ = collect(raw,1000)
        assert first==(expected,0,0) and rows=={0,2**64-1}
        assert rounded(a*(2-g))!=rounded(b*(2-g))
        assert (rounded(a*g)==rounded(b*g))==(expected==g)


def main():
    toy()
    bank = panels()
    designs = options(masks(bank))
    raw = data_for(bank)
    previous = set()
    lower = 7
    for ppm in PPM:
        keys,first,count = collect(raw,ppm)
        assert previous<=keys
        previous = keys
        live = [d for d in designs if all(mask(d)&k for k in keys)]
        print('band',ppm,'events',count,'distinct',len(keys),'retained',len(live))
        if first is not None:
            g,i,j = first
            print('impossible',g,TIMES[i//96],TIMES[j//96],i%96,j%96,*full_witness(raw,g,i,j))
            lower = 65
            continue
        rows = compact(positions(k) for k in keys)
        answers = all_best(rows)
        z = min(answers)
        assert len(z)>=lower and all(mask(z)&k for k in keys)
        assert (set(live)==answers if len(z)==7 else not live)
        lower = len(z)
        print('minimum',len(z),'count',len(answers),'first',*z)


if __name__=='__main__':
    main()
