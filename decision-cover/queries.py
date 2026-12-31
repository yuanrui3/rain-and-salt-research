"""Small exact comparison of querying one forecast member at a time."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product

from missing import bounds
from replacement import PARTS, TABLES, choice, valid


def evaluate(weights,parts):
    winners = {t:choice(weights,t) for t in TABLES if valid(t,parts)}
    slots = (0,1,2)

    @lru_cache(None)
    def tree(rows,left):
        if len({winners[t] for t in rows})==1:
            return 0
        totals = []
        for i in left:
            buckets = defaultdict(list)
            for row in rows:
                buckets[row[i]].append(row)
            rest = tuple(j for j in left if j!=i)
            totals.append(len(rows)+sum(tree(tuple(v),rest) for v in buckets.values()))
        return min(totals)

    @lru_cache(None)
    def possible(known):
        return bounds(weights,parts,known)

    fixed = Counter()
    lower = 0
    for t,action in winners.items():
        lengths = []
        for order in permutations(slots):
            seen = [None]*3
            for n,i in enumerate(order,1):
                seen[i] = t[i]
                options = possible(tuple(seen))
                assert action in options
                if len(options)==1:
                    break
            assert options=={action}
            lengths.append(n)
            fixed[order] += n
        lower += min(lengths)

    def cost(first,seconds):
        total = 0
        for t,action in winners.items():
            j = seconds[t[first]]
            seen = [None]*3
            for i in (first,j,3-first-j):
                total += 1
                seen[i] = t[i]
                options = possible(tuple(seen))
                if len(options)==1:
                    break
            assert options=={action}
        return total

    adaptive = tree(tuple(winners),slots)
    assert adaptive==min(cost(i,rule) for i in slots
                         for rule in product([j for j in slots if i!=j],repeat=4))
    best = min(fixed.values())
    heavy = fixed[tuple(sorted(slots,key=lambda i:-weights[i]))]
    full = 3*len(winners)
    assert lower<=adaptive<=best<=heavy<=full
    return Counter(full=full,heavy=heavy,fixed=best,adaptive=adaptive,
                   hindsight=lower,improved=int(adaptive<best),pairs=1)


def run(weights):
    totals = {'nested':Counter(),'crossed':Counter()}
    for p,q in product(PARTS,repeat=2):
        crossed = p!=q and len(set(p))==len(set(q))==2
        totals['crossed' if crossed else 'nested'].update(evaluate(weights,(p,q)))
    return totals


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    expected = {(1,2,3):((668,660,594),(140,138,116)),
                (2,2,3):((800,768,663),(158,128,108)),
                (1,3,5):((506,498,477),(124,122,108))}
    for w,rows in expected.items():
        original,reverse = run(w),run(w[::-1])
        for group,c in original.items():
            assert all(c[k]==reverse[group][k] for k in c if k!='heavy')
            j = int(group=='crossed')
            assert (c['heavy'],c['fixed'],c['hindsight'])==rows[j]
            assert c['full']==(1164,288)[j] and c['improved']==0
            print(w,group,dict(c))
