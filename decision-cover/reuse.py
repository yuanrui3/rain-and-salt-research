"""Compare charging per call with paying for each distinct forecast stage."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from functools import lru_cache
from itertools import product

from four import GROUPS, SLOTS, ORDERS, refines, tables
from missing import bounds
from replacement import choice

RATES = ((0,0),(1,1),(3,1),(1,3))
WEIGHTS = ((1,1,1,1),(1,2,3,4),(2,2,3,3),(1,2,4,8))


def exact(w,parts,stages):
    winners = {t:choice(w,t) for t in tables(parts)}
    coarse,fine = stages

    @lru_cache(None)
    def price(used,i):
        start = all(coarse[i]!=coarse[j] for j in used)
        finish = all(fine[i]!=fine[j] for j in used)
        return (1,)+tuple(r*start+s*finish for r,s in RATES[1:])

    @lru_cache(None)
    def tree(rows,used):
        if len({winners[t] for t in rows})==1:
            return (0,)*4
        alternatives = []
        for i in SLOTS:
            if i in used:
                continue
            groups = defaultdict(list)
            for t in rows:
                groups[t[i]].append(t)
            children = [tree(tuple(v),used|{i}) for v in groups.values()]
            alternatives.append(tuple(len(rows)*cost+sum(v[k] for v in children)
                                      for k,cost in enumerate(price(used,i))))
        return tuple(map(min,zip(*alternatives)))

    @lru_cache(None)
    def active(used):
        by_observation = defaultdict(Counter)
        for t,y in winners.items():
            by_observation[tuple(t[j] for j in sorted(used))][y] += 1
        return sum(sum(c.values()) for c in by_observation.values() if len(c)>1)

    fixed = []
    for order in ORDERS:
        total = [0]*4
        for n,i in enumerate(order):
            used = frozenset(order[:n])
            for k,c in enumerate(price(used,i)):
                total[k] += c*active(used)
        fixed.append(tuple(total))
    return tree(tuple(winners),frozenset()),fixed


def independent(w,parts,stages):
    # Reconstruct completions with independent unobserved input bits.
    @lru_cache(None)
    def expand(seen):
        paid = [{p[j] for j,x in enumerate(seen) if x is not None} for p in stages]
        size = 2**sum(len(set(p)-s) for p,s in zip(stages,paid))
        options = bounds(w,parts,seen)
        if len(options)==1:
            return size,{},options
        branches = {}
        for i,x in enumerate(seen):
            if x is not None:
                continue
            first,second = (p[i] not in s for p,s in zip(stages,paid))
            costs = (1,first+second,3*first+second,first+3*second)
            children = []
            for v in range(4):
                child = seen[:i]+(v,)+seen[i+1:]
                try:
                    bounds(w,parts,child)
                except ValueError:
                    continue
                children.append(child)
            assert sum(expand(c)[0] for c in children)==size
            assert set.union(*(expand(c)[2] for c in children))==options
            branches[i] = costs,children
        return size,branches,options

    @lru_cache(None)
    def solve(seen):
        size,branches,_ = expand(seen)
        if not branches:
            return (0,)*4
        return tuple(min(cost[k]*size+sum(solve(c)[k] for c in children)
                         for cost,children in branches.values()) for k in range(4))

    root = (None,)*4
    for t in tables(parts):
        assert expand(t)[2]=={choice(w,t)}
    fixed = []
    for order in ORDERS:
        nodes = [root]
        total = [0]*4
        for i in order:
            following = []
            for seen in nodes:
                size,branches,_ = expand(seen)
                if not branches:
                    continue
                cost,children = branches[i]
                if seen==root:
                    assert min(cost)>0
                for k,c in enumerate(cost):
                    total[k] += c*size
                following.extend(children)
            nodes = following
        assert all(not expand(v)[1] for v in nodes)
        fixed.append(tuple(total))
    return solve(root),fixed


def scan(w):
    result = defaultdict(Counter)
    for p,q in product(GROUPS,repeat=2):
        if refines(p,q):
            stages = q,p
        elif refines(q,p):
            stages = p,q
        else:
            continue
        a,orders = exact(w,(p,q),stages)
        assert (a,orders)==independent(w,(p,q),stages)
        fixed = tuple(map(min,zip(*orders)))
        baseline = [o for o in orders if o[0]==fixed[0]]
        for k,rate in enumerate(RATES):
            c = result['equal' if p==q else 'strict',rate]
            lo,hi = min(o[k] for o in baseline),max(o[k] for o in baseline)
            assert 0<a[k]<=fixed[k]<=lo<=hi
            better,flat = a[k]<fixed[k],a[0]<fixed[0]
            c.update(dict(n=1,f=fixed[k],a=a[k],improved=int(better),
                          gain=int(better and not flat),loss=int(flat and not better),
                          lo=lo,hi=hi,all_bad=int(lo>fixed[k]),some_bad=int(hi>fixed[k])))
            c['peak'] = max(c['peak'],F(fixed[k]-a[k],fixed[k]))
    return result


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    expected = Path(__file__).with_name('Reuse.md').read_text(encoding='utf-8').splitlines()
    report = []
    for w,control in zip(WEIGHTS,((11738,11738),(10324,10282),(11028,10958),(6406,6402))):
        rows = scan(w)
        if w!=w[::-1]:
            assert rows==scan(w[::-1])
        assert tuple(sum(rows[g,(0,0)][key] for g in ('equal','strict')) for key in ('f','a'))==control
        for (g,r),c in sorted(rows.items()):
            assert c['n']==(15 if g=='equal' else 90)
            assert c['improved']==rows[g,(0,0)]['improved']+c['gain']-c['loss']
            if g=='equal':
                flat = dict(zip(WEIGHTS,(1908,1660,1792,1040)))[w]
                assert c['f']==c['a']==c['lo']==c['hi']==flat*(sum(r) or 1)
            else:
                price = 'Flat' if r==(0,0) else '+'.join(map(str,r))
                fields = 'f a improved gain loss peak lo hi all_bad some_bad'.split()
                row = [''.join(map(str,w)),price]+[str(c[k]) for k in fields]
                report.append('| '+' | '.join(row)+' |')
    assert report==[line for line in expected if line.startswith('| 1') or line.startswith('| 2')][:16]
    print('PASS 420 nested cases, four cost rules and reversed weights')
