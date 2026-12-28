"""Invert cells and reject small records independently of the event traversal."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import numpy as np
from rank_time import TIMES,panels
from rank_sweep import options
from rank_repair import masks
from rank_gain_check import byte,cut,merge


def possible(raw,lo,hi):
    # A single gain interval is necessary for all bytes. Include endpoints
    # explicitly because a common cell can begin at exactly hi.
    low,high = np.empty(raw.shape[:-1],int),np.empty(raw.shape[:-1],int)
    for idx in np.ndindex(low.shape):
        a,b = raw[idx]
        low[idx],high[idx] = byte(a*lo),byte(b*hi)
    same = np.empty((64,480,480),dtype=bool)
    for p in range(64):
        same[p] = ((low[0,:,p,None]<=high[1,:,p])&(high[0,:,p,None]>=low[1,:,p]))

    @lru_cache(None)
    def intervals(i,j,p):
        a,b = raw[0,i,p]
        c,d = raw[1,j,p]
        start,end = max(low[0,i,p],low[1,j,p]),min(high[0,i,p],high[1,j,p])
        return merge((cut(min(b,d),v),cut(max(a,c),v+1)) for v in range(start,end+1))

    def inspect(selected,all_pairs=False):
        match = np.ones((480,480),dtype=bool)
        for p in selected:
            match &= same[p]
        first = None
        for i,j in np.argwhere(match):
            i,j = int(i),int(j)
            # Initial domain includes hi. Intersect half-open intervals
            # first, then test the original closed right endpoint.
            cells = [(lo,F(2))]
            for p in selected:
                cells = merge((max(a,c),min(b,d)) for a,b in cells for c,d in intervals(i,j,p)
                              if max(a,c)<=hi)
                if not cells:
                    break
            if cells:
                row = cells[0][0],TIMES[i//96],TIMES[j//96],i%96,j%96
                first = row if first is None else min(row,first)
                if not all_pairs:
                    break
        return first
    return inspect


def at(raw,g):
    box = np.fromiter((byte(x*g) for x in raw.flat),dtype=np.uint8).reshape(raw.shape)
    code = np.zeros((480,480),dtype=np.uint64)
    for p in range(64):
        x,y = box[0,:,p],box[1,:,p]
        code <<= 1
        code |= np.maximum(x[:,None,0],y[:,0])>np.minimum(x[:,None,1],y[:,1])
    return set(map(int,np.unique(code)))


def reject(rows,k):
    # Keep inclusion-minimal bit masks. Every feasible answer must intersect
    # the next mask. Memoize the outstanding rows, not the picked positions.
    small = []
    for m in sorted(rows,key=lambda x:(x.bit_count(),x)):
        if all(m&r!=r for r in small):
            small.append(m)
    covers = [sum(1<<i for i,r in enumerate(small) if r>>p&1) for p in range(64)]
    @lru_cache(None)
    def find(outstanding,left):
        if not outstanding:
            return True
        if left==0:
            return False
        target = outstanding&-outstanding
        return any(find(outstanding&~c,left-1) for c in covers if c&target)
    return not find((1<<len(small))-1,k)


def main():
    bank = panels()
    designs = options(masks(bank))
    raw = np.array([[[r[-1][p][1] for p in range(64)] for t in TIMES for r in bank[t][h]]
                    for h in range(2)],dtype=object)
    report = Path(__file__).with_name('rank-budget.txt').read_text().splitlines()
    constraints = set()
    for line,solution in zip(report[::2],report[1::2],strict=True):
        ppm = int(line.split()[1])
        d = F(ppm,10**6)
        check = possible(raw,1-d,1+d)
        survivors = [z for z in designs if check(z) is None]
        assert len(survivors)==int(line.split()[-1])
        r = solution.split()
        if r[0]=='impossible':
            first = check(tuple(range(64)),True)
            assert first==(F(r[1]),*map(int,r[2:6]))
            g,a,b,i,j = first
            for cand in (raw[0,TIMES.index(a)*96+i],raw[1,TIMES.index(b)*96+j]):
                for v,(x,y) in zip(map(int,r[6:]),cand,strict=True):
                    assert (2*v-1)<=510*g*y and 510*g*x<(2*v+1)
            print(ppm,'full_match',first[0],f'{float((g-1)*10**6):.9f}')
            continue
        size = int(r[1])
        ids = tuple(map(int,r[5:]))
        assert len(ids)==size and check(ids) is None
        for gain in dict.fromkeys([1-d,1+d,1-d/2,1+d/2]):
            constraints.update(at(raw,gain))
        assert reject(constraints,size-1),ppm
        print(ppm,'retained',len(survivors),'smaller_rejected',size-1,'checked',*ids)


if __name__=='__main__':
    main()
