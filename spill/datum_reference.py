"""Disjoint sets and a direct pass over the 23-bit map space."""
from itertools import combinations
import numpy as np

# Index i = 4*x + y, source at i = 1.
EDGES = sorted((i,i+4*dx+dy) for i in range(16)
               for dx,dy in ((0,1),(1,0),(1,-1))
               if i//4+dx<4 and 0<=i%4+dy<4)
WALL = [(i,j) for i,j in EDGES if i//4==1 and j//4==2]
GATE = (5,9)
assert len(EDGES)==33 and len(WALL)==7 and GATE in WALL


def connected(level,opened,mask,strict=False):
    """Effective comparisons via actual signed half-unit offsets."""
    def allowed(h,i):
        if strict:
            return h<level
        return 2*h+(1 if mask>>i&1 else -1)<=2*level
    wet = [allowed((2,1,2,3)[i%4],i) for i in range(16)]
    if not wet[1]:
        return 0
    parent = list(range(16))
    def root(i):
        while i!=parent[i]:
            i = parent[i]
        return i
    for i,j in EDGES:
        if not wet[i] or not wet[j]:
            continue
        if (i,j) in WALL:
            h = 1 if opened and (i,j)==GATE else 3
            if not allowed(h,16+WALL.index((i,j))):
                continue
        parent[root(i)] = root(j)
    return sum(1<<i for i in range(16) if root(i)==root(1))


def tables(check):
    # Each table maps a level's vertex bits and relevant edge bits to wet sets.
    vertex_masks = np.arange(65536,dtype=np.uint32)
    output = []
    for level,rows,edges in ((1,[1],[WALL.index(GATE)]),(2,[0,2],[]),(3,[3],range(7))):
        vertices = [i for i in range(16) if i%4 in rows]
        ids = vertices+[16+i for i in edges]
        wet = np.empty((1<<len(ids),2),dtype=np.uint16)
        for j in range(len(wet)):
            mask = sum(((j>>k)&1)<<b for k,b in enumerate(ids))
            pair = tuple(connected(level,v,mask) for v in (True,False))
            assert pair==check(level,mask)
            if level==2:
                assert pair==check(level,mask|(1<<(16+WALL.index(GATE))))
            wet[j] = pair
        index = sum(((vertex_masks>>b)&1)<<k for k,b in enumerate(vertices))
        blocks = []
        for i in range(1<<len(edges)):
            blocks.append(wet[index+(i<<len(vertices))].T.copy())
        output.append(blocks)
    return output


def exhaustive(check):
    # Batch all 65,536 vertex assignments at fixed wall bits. For the
    # history count a map needs just the set of strict threshold pairs
    # present. Retain equal thresholds separately for site-level checks.
    one,two,three = tables(check)
    strict_pairs = list(combinations(range(1,5),2))
    first = {}
    sites = {(o,c):0 for c in range(1,5) for o in range(1,c+1)}
    total = 0
    zero = np.zeros((2,65536),dtype=np.uint16)
    full = np.full_like(zero,65535)
    for wall in range(128):
        reach = [zero,one[(wall>>WALL.index(GATE))&1],two[0],three[wall],full]
        changes = [None]+[a^b for a,b in zip(reach,reach[1:])]
        kinds = np.zeros(65536,dtype=np.uint8)
        covered = np.zeros(65536,dtype=np.uint16)
        for o,c in sites:
            exact = changes[o][0]&changes[c][1]
            assert not np.any(exact&covered)
            covered |= exact
            sites[o,c] |= int(np.bitwise_or.reduce(exact))
            if o!=c:
                kinds[exact!=0] |= 1<<strict_pairs.index((o,c))
        assert np.all(covered==65535)
        total += len(kinds)
        distinct,positions = np.unique(kinds,return_index=True)
        for key,pos in zip(distinct,positions,strict=True):
            pairs = tuple(p for i,p in enumerate(strict_pairs) if int(key)>>i&1)
            first.setdefault(pairs,(wall<<16)+int(pos))
    assert total==1<<23
    return first,sites


def differs(levels,o,c):
    # A common wetting from tick four onward erases any earlier discrepancy.
    if max(levels[3:])>=o:
        return False
    latest = lambda h:next((t for t in (2,1,0) if levels[t]>=h),-1)
    return latest(o)!=latest(c)


def independent(rows,check):
    first,sites = exhaustive(check)
    effects = {key:{j for j,(levels,_) in enumerate(rows) if differs(levels,*key)}
               for key in sites}
    on_maps = {mask:set().union(*(effects[p] for p in pairs))
               for pairs,mask in first.items()}
    certain,possible = [],[]
    for i in range(16):
        options = [effects[p] for p,m in sites.items() if (m>>i)&1]
        certain.append(set.intersection(*options))
        possible.append(set.union(*options))
    return on_maps,certain,possible


def replay(rows,mask,strict=False):
    # Rebuild full graphs directly, without grouping by signs or thresholds.
    wet = {(z,v):connected(z,v,mask,strict) for z in range(5) for v in (False,True)}
    out = [set() for _ in range(16)]
    for j,(levels,_) in enumerate(rows):
        for i in range(16):
            last = []
            for first_tick in (1,4):
                last.append(max((t for t,z in enumerate(levels,1)
                                 if wet[z,t>=first_tick]&(1<<i)),default=0))
            assert last[0]>=last[1]
            if last[0]!=last[1]:
                out[i].add(j)
    return out
