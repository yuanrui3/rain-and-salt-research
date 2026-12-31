"""A selected four-member example with partial payment for cached work."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations

from reuse import exact, independent, ORDERS, tables, choice, bounds

WEIGHT = (1,1,1,1)
PARTS = ((0,0,1,2),(0,1,2,3))


def direct():
    # For each true table stop the first time all compatible tables agree.
    winners = {t:choice(WEIGHT,t) for t in tables(PARTS)}
    assert len(winners)==128
    for order in ORDERS:
        calls,first = 0,0
        for t,action in winners.items():
            paid = set()
            compatible = list(winners)
            for i in order:
                calls += 1
                paid.add(PARTS[0][i])
                compatible = [r for r in compatible if r[i]==t[i]]
                if all(winners[r]==action for r in compatible):
                    break
            first += len(paid)
        yield calls,first


def optimum(lines,x,h):
    bills = {line:n+x*(f+h*(n-f)) for line in lines for n,f in [line]}
    value = min(bills.values())
    return value,{k for k,v in bills.items() if v==value}


def check():
    raw = list(direct())
    lines = set(raw)
    assert lines=={(378,344),(404,316),(410,376),(428,300)}
    choices,cost = exact(WEIGHT,PARTS,PARTS)
    assert (choices,cost)==independent(WEIGHT,PARTS,PARTS)
    assert [(c[0],c[1]-c[0]) for c in cost]==raw
    assert raw[ORDERS.index((0,2,3,1))]==(378,344)
    assert raw[ORDERS.index((0,2,1,3))]==(404,316)
    knots = {F(b-a,u-v) for (a,u),(b,v) in combinations(lines,2) if u!=v}
    xs = sorted({F(0)}|{x for x in knots if x>=0})
    for x in xs+[(a+b)/2 for a,b in zip(xs,xs[1:])]+[max(xs)+1]:
        winners = set()
        if x<=F(13,14):
            winners.add((378,344))
        if F(13,14)<=x<=F(3,2):
            winners.add((404,316))
        if x>=F(3,2):
            winners.add((428,300))
        assert optimum(lines,x,0)[1]==winners
    assert optimum(lines,1,F(1,27))[1]=={(378,344),(404,316)}
    # Here the fine groups are all singletons. A query always pays 1+h,
    # then pays an extra 1-h on the first visit to a coarse group.
    assert PARTS[1]==tuple(range(4))
    for h in (F(0),F(1,2),F(1)):
        # Exact reweighting of the comparison, using separate recursions
        # independent of the three fixed stage rates.
        @lru_cache(None)
        def rows_cost(rows,left):
            if len({choice(WEIGHT,t) for t in rows})==1:
                return 0
            alternatives = []
            for i in left:
                groups = [[t for t in rows if t[i]==v] for v in range(4)]
                hit = any(j not in left and PARTS[0][j]==PARTS[0][i] for j in range(4))
                charge = 1+(h if hit else 1)
                alternatives.append(len(rows)*charge+sum(
                    rows_cost(tuple(g),left-{i}) for g in groups if g))
            return min(alternatives)

        @lru_cache(None)
        def mean(seen):
            if len(bounds(WEIGHT,PARTS,seen))==1:
                return 0
            options = []
            for i,x in enumerate(seen):
                if x is not None:
                    continue
                other = seen[1-i] if i<2 else None
                values = range(4) if other is None else (other&1,2+(other&1))
                future = sum(mean(seen[:i]+(v,)+seen[i+1:]) for v in values)
                options.append((2 if other is None else 1+h)+F(future,len(values)))
            return min(options)
        adaptive = rows_cost(tuple(tables(PARTS)),frozenset(range(4)))
        assert adaptive==128*mean((None,)*4)
        fixed,who = optimum(lines,1,h)
        assert adaptive<=fixed
        assert (fixed,adaptive)=={0:(720,680),F(1,2):(739,719),1:(756,756)}[h]
        print(h,fixed,adaptive,sorted(who))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
