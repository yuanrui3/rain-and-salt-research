"""Can a different scalar gain explain the same synthetic observation?"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
from rank_gain_check import byte,cut,L,U,invert
from rank_graph import SEVEN,context,inverse
from rank_group import trace
from rank_family import reduce_rows,independent
from rank_budget import data_for
from rank_time import panels


def propagate(x,y):
    g = h = L
    while g<=U and h<=U:
        before = g,h
        for (a,b),(c,d) in zip(x,y,strict=True):
            if byte(g*a)>byte(h*d):
                h = cut(d,byte(g*a))
            if byte(h*c)>byte(g*b):
                g = cut(b,byte(h*c))
        if before==(g,h):
            return before
    return None


def sweep(x,y):
    # Hold the left bytes fixed on each cell and solve for the right gain.
    events = {L,U}
    for row in x:
        for slope in row:
            events.update(F(2*v-1,510)/slope
                          for v in range(byte(L*slope)+1,byte(U*slope)+1))
    for g in sorted(events):
        lo,hi = L,F(2)
        for (a,b),(c,d) in zip(x,y,strict=True):
            lo = max(lo,(F(2*byte(g*a)-1,510))/d)
            hi = min(hi,(F(2*byte(g*b)+1,510))/c)
            if hi<=lo or lo>U:
                break
        else:
            return True
    return False


def toys():
    z = F(201,510)
    left,right = [(z/L,z/L)],[(z/U,z/U)]
    assert propagate(left,right)==(L,U) and sweep(left,right)
    center = [(z,z)]
    low = [(F(100,255),F(100,255))]
    x,y = left+center,right+low
    assert propagate(x,y)==(L,U) and sweep(x,y)
    assert not invert(x,y) and byte(U*z)>byte(U*low[0][1])
    assert propagate(left+low,right+center) is None and not sweep(left+low,right+center)


def main():
    toys()
    raw = data_for(panels())
    groups = trace(raw)
    designs = independent(reduce_rows(set().union(*(groups[i,i] for i in range(15)))))
    assert len(designs)==58
    screen = {}
    for p in range(64):
        lo = np.array([[byte(x*L) for x in row] for row in raw[:,:,p,0]])
        hi = np.array([[byte(x*U) for x in row] for row in raw[:,:,p,1]])
        screen[p] = (lo[0,:,None]<=hi[1])&(lo[1]<=hi[0,:,None])

    def eligible(ids):
        return np.argwhere(np.logical_and.reduce([screen[p] for p in ids]))

    @lru_cache(None)
    def test(ids,i,j,check):
        x,y = raw[0,i,list(ids)],raw[1,j,list(ids)]
        result = propagate(x,y)
        if check:
            assert (result is not None)==sweep(x,y)
        if result:
            g,h = result
            assert L<=g<=U and L<=h<=U
            for (a,b),(c,d) in zip(x,y,strict=True):
                assert max(byte(g*a),byte(h*c))<=min(byte(g*b),byte(h*d))
        return result

    def flag(i):
        return context(i)%3==0

    for ids in (SEVEN,tuple(range(64))):
        rows = eligible(ids)
        assert len(rows)<=100000
        matches = {(int(i),int(j)):w for i,j in rows if (w:=test(ids,i,j,True))}
        shared = inverse(raw,ids)
        assert shared<=matches.keys()
        print('bytes',len(ids),'screen',len(rows))
        for name,key in [('all',lambda i:0),('context',context),('flag',flag)]:
            keep = sorted((i,j) for i,j in matches if key(i)==key(j))
            print(name,'shared',len(shared.intersection(keep)),'unknown',len(keep),
                  'first',*(list(keep[0])+list(matches[keep[0]]) if keep else ['none']))

    summary = Counter()
    for ids in sorted(designs):
        rows = eligible(ids)
        if any(context(i)==context(j) and test(ids,i,j,False) for i,j in rows):
            continue
        summary['context'] += 1
        edges = {(context(i),context(j)) for i,j in rows if test(ids,i,j,False)}
        summary['binary'] += any(all(((v>>a)^(v>>b))&1 for a,b in edges)
                                 for v in range(0,1<<15,2))
        summary['flag'] += all((a%3==0)!=(b%3==0) for a,b in edges)
    print('designs',len(designs),'context',summary['context'],
          'binary',summary['binary'],'flag',summary['flag'])


if __name__=='__main__':
    main()
