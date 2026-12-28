"""Joint consistency of observed responses and drifting calibration."""
from itertools import product
from hashlib import sha256
from collections import Counter
import numpy as np
from contact_slew import ROOT,records

PLAN = 'a27cc8dbd66f08b75d2ce565f65b3ebb98eb7808c6036c45d1af1d255ddf00b9'
LIMITS = (0,5,10,20,40,60,80,120,None)


def options(y,reset,r,s,k):
    # Node 0 is the origin, 1..13 the response, 14..26 negative offset.
    # D[u,v] bounds potential(v) minus potential(u).
    d = np.full((27,27),10**8,dtype=np.int64)
    np.fill_diagonal(d,0)

    def box(u,v,lo,hi):
        d[u,v] = hi
        d[v,u] = -lo

    cap = 20-2*r
    for t,value in enumerate(y):
        i,j = t+1,t+14
        box(0,j,-cap,cap)
        box(j,i,value-2*r,value+2*r)
        if t<2:
            box(0,i,0,0)
        if t and not (reset and t==6):
            box(j-1,j,-s,s)
        if t>=5 and k is not None:
            box(i-1,i,-k,k)
    for v in range(27):
        np.minimum(d,d[:,v,None]+d[None,v,:],out=d)
        if d.diagonal().min()<0:
            return set()

    result = set()
    # At entry, all strictly later samples have already been made quiet.
    for i in range(13,2,-1):
        if max(d[0,i],d[i,0])>10:
            result.add('C' if i>=11 else str(i-1))
        for a,b in [(0,i),(i,0)]:
            if d[b,a]<-10:
                return result
            if d[a,b]>10:
                np.minimum(d,d[:,a,None]+10+d[None,b,:],out=d)
    return result|{'N'}


def main():
    assert __debug__ and sha256((ROOT/'ContactRatePlan.md').read_bytes()).hexdigest()==PLAN
    curves = records()
    print('reset s case r K0 K5 K10 K20 K40 K60 K80 K120 free')
    counts = Counter()
    for reset,s in product(range(2),repeat=2):
        for name,(_,v) in curves.items():
            y = [a for a,b in v['signed']]
            for r in range(11):
                rows = [options(y,reset,r,s,k) for k in LIMITS]
                assert rows[-1] and all(a<=b for a,b in zip(rows,rows[1:]))
                print(reset,s,name,r,*(''.join(sorted(v)) or '-' for v in rows))
                for k,z in zip(LIMITS,rows):
                    counts[reset,s,k,len(rows[-1])>1,min(len(z),2)] += 1
    print('reset s K definite_invalid ambiguous_invalid definite_kept resolved ambiguous')
    for a,b,k in product(range(2),range(2),LIMITS):
        cells = [counts[a,b,k,c,n] for c,n in [(0,0),(1,0),(0,1),(1,1),(1,2)]]
        assert sum(cells)==121
        print(a,b,'free' if k is None else k,*cells)


if __name__=='__main__':
    main()
