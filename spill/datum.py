"""Primary shared-terrain analysis using grouped stage sets and forward moisture."""
from fractions import Fraction as F
from functools import reduce
from operator import or_

from datum_groups import classes
from gate import histories, ledger
from passage import SITES, SOURCE, triangle_graph

GRAPHS = {v:triangle_graph(v) for v in (False,True)}
WALL = sorted((p,q) for p in SITES for q,c in GRAPHS[False][p].items() if c and p<q)
BITS = {key:1<<i for i,key in enumerate([*SITES,*WALL])}
PASSAGE = BITS[((1,1),(2,1))]
ALL = (1<<23)-1
assert len(WALL)==7 and sum(BITS.values())==ALL
BLOCKS = [sum(BITS[x,y] for x,y in SITES if 1+abs(y-1)==z) for z in (1,2,3)]
BLOCKS[2] |= sum(BITS[e] for e in WALL if BITS[e]!=PASSAGE)
assert sum(BLOCKS)+PASSAGE==ALL


def reached(z,mask,opened):
    graph = GRAPHS[opened]
    def passable(key,h):
        return z>=h+bool(BITS.get(key,0)&mask)
    if not passable(SOURCE,1):
        return 0
    pending = [SOURCE]
    seen = BITS[SOURCE]
    while pending:
        p = pending.pop()
        for q,c in graph[p].items():
            if seen&BITS[q] or not passable(q,1+abs(q[1]-1)):
                continue
            if passable(tuple(sorted((p,q))),c):
                pending.append(q)
                seen |= BITS[q]
    return seen


def access(z,mask):
    return reached(z,mask,True),reached(z,mask,False)


def direct(levels,o,c):
    x = y = F(0)
    for i,z in enumerate(levels):
        x = F(1) if z>=o else x/2
        y = F(1) if z>=(c if i<3 else o) else y/2
    assert x>=y
    return x!=y


def make_table(inputs):
    return {(o,c):sum(1<<i for i,z in enumerate(inputs) if direct(z,o,c))
            for c in range(1,5) for o in range(1,c+1)}


def flags(pairs,table):
    # The first reachable stage is one plus the number of missed levels 1..3.
    for i in range(16):
        bit = 1<<i
        o = 4-sum(bool(a&bit) for a,b in pairs)
        c = 4-sum(bool(b&bit) for a,b in pairs)
        yield table[o,c]


def combine(values):
    return reduce(or_,values,0)


def summary():
    data = [ledger(q) for q in histories()]
    assert len(data)==360
    table = make_table([z for z,_ in data])
    full = (1<<len(data))-1
    positive = sum(1<<i for i,(_,spill) in enumerate(data) if spill)
    zones = {'all':full,'positive':positive,'zero':full^positive}
    assert positive.bit_count()==180
    any_site,each_site = [0]*16,[full]*16
    possible,always = 0,full
    limits = {k:[(361,ALL),(1,ALL)] for k in zones}
    analyzed = 0
    for pairs,n,mask in classes(BLOCKS,PASSAGE,access):
        analyzed += n
        changed = list(flags(pairs,table))
        union = combine(changed)
        possible |= union
        always &= union
        for i,events in enumerate(changed):
            each_site[i] &= events
            any_site[i] |= events
        for zone,eligible in zones.items():
            count = (eligible&union).bit_count()
            lo,hi = limits[zone]
            limits[zone] = [min(lo,(count,mask)),min(hi,(-count,mask))]
    assert analyzed==1<<23
    controls = [list(flags([access(z,m) for z in (1,2,3)],table)) for m in (0,ALL)]
    by_zone = {}
    for name,eligible in zones.items():
        (lo,u),(neg,v) = limits[name]
        by_zone[name] = (eligible,lo,u,-neg,v)
    return by_zone,always,possible,each_site,any_site,controls


def report(result):
    zones,always,possible,each_site,any_site,controls = result
    print('stratum n min min_mask max max_mask every some_only none site_every site_some_only site_none')
    for name,(eligible,lo,u,hi,v) in zones.items():
        n = eligible.bit_count()
        a,b = [(eligible&w).bit_count() for w in (always,possible)]
        x,y = [sum((eligible&w).bit_count() for w in rows) for rows in (each_site,any_site)]
        assert a<=lo<=hi<=b<=n and 0<=x<=y<=16*n
        print(name,n,lo,u,hi,v,a,b-a,n-b,x,y-x,16*n-y)
    print('stratum low high common low_sites high_sites common_sites')
    for name,(eligible,*_) in zones.items():
        left,right = controls
        rows = left,right,[p&q for p,q in zip(left,right,strict=True)]
        a,b = [combine(lst)&eligible for lst in (left,right)]
        print(name,a.bit_count(),b.bit_count(),(a&b).bit_count(),
              *(sum((eligible&w).bit_count() for w in row) for row in rows))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(summary())
