"""Trace-to-midpoint differences in increasing heat, one bin at a time."""
from fractions import Fraction as Q


def encode(h,n):
    if not 0<=h<=1:
        raise ValueError('Outside the liquid domain')
    return min(n-1,int(n*Q(h)))


def sweep(initial,groups,slots,n,canonical):
    # Even half-cells are left of the representative. Odd ones are right.
    assert len(groups)==len(slots) and slots==sorted(slots)
    live = [tuple(map(int,p)) for p in initial]
    pos = 0
    for bin_id in range(n):
        start = pos
        while pos<len(slots) and slots[pos]//2==bin_id:
            pos += 1
        middle = start
        while middle<pos and slots[middle]==2*bin_id:
            middle += 1
        touched = {k for z in range(start,pos) for k,_,_ in groups[z][2]}
        saved = {k:live[k] for k in touched}
        def update(state,z):
            for k,c,j in groups[z][2]:
                pair = list(state[k])
                assert pair[c]==j+1
                pair[c] = j
                state[k] = tuple(pair)
        for z in range(start,middle):
            update(saved,z)
        for z in range(start,pos+1):
            raw = {k for k in touched if live[k]!=saved[k]}
            grouped = {k:(live[k],saved[k]) for k in sorted(raw)
                       if canonical(*live[k])!=canonical(*saved[k])}
            yield bin_id,z,raw,grouped
            if z<pos:
                update(live,z)
    assert pos==len(slots)


def peaks(rows,fields):
    import numpy as np
    best = [None,None]
    cache = {}
    for ix,row in enumerate(rows):
        for k in sorted(row):
            a,b = row[k]
            if (a,b) not in cache:
                n,r = fields[a]
                m,s = fields[b]
                ds = np.linalg.norm(n-m,axis=1),np.abs(r-s)
                cache[a,b] = [(float(d.max()),int(d.argmax())) for d in ds]
            for c,(v,site) in enumerate(cache[a,b]):
                if best[c] is None or v>best[c][0]:
                    best[c] = v,ix,k,site
    return best
