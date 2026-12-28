"""Enumerate all minimal same-context designs and all compatible binary labels."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from rank_group import trace
from rank_graph import SEVEN,context,inverse
from rank_count import mask,positions
from rank_bit import L,U
from rank_frontier_check import conflict
from rank_budget import all_best,data_for
from rank_time import panels


def reduce_rows(data):
    small = []
    for m in sorted(data,key=lambda r:(r.bit_count(),r)):
        if not any(m&r==r for r in small):
            small.append(m)
    return small


def independent(rows):
    hit = [sum(1<<j for j,m in enumerate(rows) if m>>i&1) for i in range(64)]
    @lru_cache(None)
    def solve(left,k):
        if not left:
            assert k==0
            return {0}
        if not k:
            return set()
        row = rows[(left&-left).bit_length()-1]
        return {v|(1<<p) for p in positions(row)
                for v in solve(left&~hit[p],k-1)}
    return {positions(v) for v in solve((1<<len(rows))-1,7)}


def main():
    raw = data_for(panels())
    groups = trace(raw)
    same = set().union(*(groups[i,i] for i in range(15)))
    rows = reduce_rows(same)
    designs = all_best(tuple(frozenset(positions(m)) for m in rows))
    assert designs==independent(rows) and SEVEN in designs
    assert len(designs)<=100000
    joined = {}
    for a,b in combinations(range(15),2):
        candidates = groups[a,b]|groups[b,a]
        joined[a,b] = [(m,candidates[m]) for m in reduce_rows(candidates)]
    @lru_cache(None)
    def verify(m,g,i,j):
        assert L<=g<=U and conflict(raw[0,i],raw[1,j],g)==m
        return tuple(sorted((context(i),context(j))))
    @lru_cache(None)
    def cuts(edges):
        return [v for v in range(0,1<<15,2)
                if all(((v>>a)^(v>>b))&1 for a,b in edges)]
    compatible = defaultdict(list)
    summary = Counter()
    for ids in sorted(designs):
        v = mask(ids)
        edges = []
        for edge,tests in joined.items():
            for m,w in tests:
                if not v&m:
                    assert verify(m,*w)==edge
                    edges.append(edge)
                    break
        valid = cuts(tuple(edges))
        if ids==SEVEN:
            assert len(edges)==50 and len(valid)==1
        summary[len(valid)] += 1
        for bit in valid:
            compatible[bit].append(ids)
    print('designs',len(designs),'bipartite',len(designs)-summary[0],
          'nonbipartite',summary[0],'partitions',len(compatible))
    print('partitions_per_design',*[f'{k}:{n}' for k,n in sorted(summary.items())])
    assert len(compatible)<=100
    hist = Counter()
    for bit,sets in sorted(compatible.items()):
        size = min(bit.bit_count(),15-bit.bit_count())
        hist[size] += len(sets)
        ids = min(sets)
        for design in sets:
            assert all(((bit>>context(i))^(bit>>context(j)))&1 for i,j in inverse(raw,design))
        print('ones',','.join(map(str,positions(bit))),'smaller',size,'designs',len(sets),'first',*ids)
    print('assignments_by_smaller_size',*[hist[k] for k in range(8)])


if __name__=='__main__':
    main()
