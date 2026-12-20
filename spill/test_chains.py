"""When site order changes, split a tiny threshold table into ordered groups."""
from itertools import combinations, combinations_with_replacement, product

from reachable_clock import fixed
from test_reachable_clock import intervals


def precedes(x,y):
    return all(a<=b for a,b in zip(x,y,strict=True))


def partition(sites):
    # Distinct threshold vectors. Use two copies of every vertex for matching.
    vertices = sorted(set(sites))
    edges = {x:[y for y in vertices if x!=y and precedes(x,y)] for x in vertices}
    prev = {}
    def add(x,seen):
        for y in edges[x]:
            if y in seen:
                continue
            seen.add(y)
            if y not in prev or add(prev[y],seen):
                prev[y] = x
                return True
        return False
    for x in vertices:
        add(x,set())
    nxt = {x:y for y,x in prev.items()}
    groups = []
    for x in vertices:
        if x in prev:
            continue
        path = [x]
        while path[-1] in nxt:
            path.append(nxt[path[-1]])
        groups.append(path)
    return groups


def width(sites):
    def separate(a,b):
        return not precedes(a,b) and not precedes(b,a)
    return max(k for k in range(len(sites)+1) for subset in combinations(sites,k)
               if all(separate(x,y) for x,y in combinations(subset,2)))


def controls():
    count = 0
    for sites in combinations_with_replacement(product((1,2,3),repeat=2),3):
        groups = partition(sites)
        assert len(groups)==width(sites)
        assert sorted(x for g in groups for x in g)==sorted(set(sites))
        for g in groups:
            assert all(precedes(x,y) for x,y in zip(g,g[1:]))
        for z in product(range(4),repeat=3):
            wet = {p:tuple(int(p[t%2]<=h) for t,h in enumerate(z)) for p in sites}
            r,b = (2,0),(1,1)
            direct = max((abs(x-y) for ticks in wet.values()
                          for x,y in intervals(r,b,ticks).values()),default=0)
            stack_errors = []
            for g in groups:
                columns = list(zip(*(wet[p] for p in g),strict=True))
                assert all(tuple(sorted(v,reverse=True))==v for v in columns)
                stack_errors.append(fixed(r,b,list(map(sum,columns)),1).error)
            assert max(stack_errors)==direct
            count += 1
    # Two sites exchange access. At both times one site is wet.
    assert len(partition([(1,2),(2,1)]))==2
    assert fixed([1],[0],[1,1],1).error==0
    assert fixed([1],[0],[1,0],1).error==1
    return count


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print(controls(),'threshold and stage schedules plus crossing control passed')
