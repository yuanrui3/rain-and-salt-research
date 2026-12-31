"""Four-member exact comparison. Query both trips together at one index."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product

from replacement import choice, PARTS
from missing import bounds

SLOTS = tuple(range(4))
GROUPS = tuple(p+(k,) for p in PARTS for k in range(2+max(p)))
ORDERS = tuple(permutations(SLOTS))


def refines(p,q):
    return all(p[i]!=p[j] or q[i]==q[j] for i in SLOTS for j in range(i))


def tables(parts):
    p,q = parts
    for a in product((0,1),repeat=1+max(p)):
        for b in product((0,2),repeat=1+max(q)):
            yield tuple(a[i]+b[j] for i,j in zip(p,q))


def enumerate_cost(w,parts):
    decisions = {t:choice(w,t) for t in tables(parts)}

    @lru_cache(None)
    def split(rows,left):
        if len({decisions[t] for t in rows})==1:
            return 0
        costs = []
        for i in left:
            buckets = defaultdict(list)
            for t in rows:
                buckets[t[i]].append(t)
            rest = tuple(j for j in left if j!=i)
            costs.append(len(rows)+sum(split(tuple(group),rest) for group in buckets.values()))
        return min(costs)

    rows = tuple(decisions)
    unresolved = {}
    for subset in product((False,True),repeat=4):
        groups = defaultdict(Counter)
        for t,d in decisions.items():
            groups[tuple(x for x,on in zip(t,subset) if on)][d] += 1
        unresolved[subset] = sum(sum(c.values()) for c in groups.values() if len(c)>1)
    fixed = min(sum(unresolved[tuple(j in order[:k] for j in SLOTS)] for k in SLOTS)
                for order in ORDERS)
    return len(rows),fixed,split(rows,SLOTS)


def check_bounds(w,parts):
    # Every unrevealed group is a free binary variable under uniform tables.
    @lru_cache(None)
    def count(seen):
        return 1 << sum(len({p[j] for j in SLOTS}-{p[j] for j in SLOTS if seen[j] is not None})
                        for p in parts)

    @lru_cache(None)
    def costs(seen):
        if len(bounds(w,parts,seen))==1:
            return 0,{}
        children = {}
        for i in SLOTS:
            if seen[i] is not None:
                continue
            fixed = 0
            for bit,p in zip((1,2),parts):
                for j,x in enumerate(seen):
                    if x is not None and p[i]==p[j]:
                        fixed |= bit
                        break
            next_rows = [seen[:i]+(v,)+seen[i+1:] for v in range(4)
                         if all(x is None or p[j]!=p[i] or not ((v^x)&bit)
                                for bit,p in zip((1,2),parts) for j,x in enumerate(seen))]
            assert len(next_rows)==1<<(2-int(bool(fixed&1))-int(bool(fixed&2)))
            assert sum(map(count,next_rows))==count(seen)
            children[i] = next_rows
        return count(seen)+min(sum(costs(v)[0] for v in vs) for vs in children.values()),children

    empty = (None,)*4
    adaptive = costs(empty)[0]
    def fixed_cost(order):
        nodes = [empty]
        total = 0
        for i in order:
            nodes = [v for node in nodes for v in costs(node)[1].get(i,())]
            total += sum(map(count,nodes))
        return total
    return count(empty),min(map(fixed_cost,ORDERS)),adaptive


def run(w):
    totals = defaultdict(Counter)
    best = {}
    for parts in product(GROUPS,repeat=2):
        label = 'nested' if refines(*parts) or refines(*parts[::-1]) else 'crossed'
        n,f,a = enumerate_cost(w,parts)
        assert n<=a<=f<=4*n
        assert (n,f,a)==check_bounds(w,parts)
        if max(w)*2>sum(w) and parts[0]==(0,0,0,0):
            # A always wins if constant one. Otherwise only the dominant B bit matters.
            assert n==a==f
        totals[label].update(dict(pairs=1,improved=int(a<f),fixed=f,adaptive=a))
        if label not in best or F(f-a,f)>best[label][0]:
            best[label] = F(f-a,f),parts,n,f,a
    return totals,best


def witness():
    w = (1,2,3,4)
    parts = ((0,0,0,1),(0,1,2,0))
    calls = 0
    for t in tables(parts):
        calls += 1
        a,b = t[0]&1,t[0]&2
        if not b:
            pick = a
        elif a:
            calls += 1
            if t[3]&1:
                pick = 1
            else:
                calls += 1+int(not (t[1]&2))
                pick = 2 if (t[1]|t[2])&2 else 1
        else:
            calls += 1+int(not (t[1]&2))
            pick = 2 if (t[1]|t[2])&2 else 0
        assert pick==choice(w,t)
    assert calls==58 and enumerate_cost(w,parts)==(32,66,58)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    assert len(GROUPS)==15
    assert choice((1,2,4,8),(2,2,2,3))==2
    assert choice((1,2,4,8),(3,3,3,3))==1
    witness()
    expected = {
        (1,1,1,1): ((0,11738,11738,0),(30,8700,8460,F(4,77))),
        (1,2,3,4): ((5,10324,10282,F(8,177)),(8,7892,7852,F(4,33))),
        (2,2,3,3): ((7,11028,10958,F(13,186)),(20,8308,8204,F(1,15))),
        (1,2,4,8): ((2,6406,6402,F(1,92)),(0,5522,5522,0)),
    }
    for w,rows in expected.items():
        totals,best = run(w)
        if w!=w[::-1]:
            other,alt = run(w[::-1])
            assert totals==other and all(best[k][0]==alt[k][0] for k in totals)
        for k,c in totals.items():
            j = int(k=='crossed')
            assert c['pairs']==(105,120)[j]
            assert (c['improved'],c['fixed'],c['adaptive'],best[k][0])==rows[j]
            print(w,k,dict(c),best[k],flush=True)
