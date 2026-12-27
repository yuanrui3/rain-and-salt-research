"""Decide strict order feasibility independently by exact elimination."""
from itertools import permutations,combinations
from math import gcd
from pathlib import Path
import dtu_order as study

ROWS = {i:tuple(int(j in group) for j in (1,3,7,11,15)) for i,group in enumerate(
    [range(1,7),range(1,11),range(1,15),range(1,17),
     range(3,17),range(7,17),range(11,17)],1)}


def feasible(seq):
    # Each tuple gives the coefficients and constant in an inequality >= 0.
    # Any strict solution scales to adjacent gaps of at least one.
    constraints = {tuple(int(i==j) for j in range(5))+(0,) for i in range(5)}
    for a,b in zip(seq,seq[1:]):
        constraints.add(tuple(y-x for x,y in zip(ROWS[a],ROWS[b]))+(-1,))
    for _ in range(5):
        lower = [v for v in constraints if v[0]>0]
        upper = [v for v in constraints if v[0]<0]
        new = {v[1:] for v in constraints if not v[0]}
        for lo in lower:
            for hi in upper:
                row = tuple(lo[0]*b-hi[0]*a for a,b in zip(lo[1:],hi[1:]))
                scale = gcd(*row) or 1
                new.add(tuple(x//scale for x in row))
        constraints = new
    return all(c>=0 for c, in constraints)


def verify():
    base,proofs = study.census()
    interleaved = set()
    for indices in combinations(range(6),3):
        up,down = iter((1,2,3)),iter((7,6,5))
        interleaved.add(tuple(next(up if j in indices else down) for j in range(6))+(4,))
    assert len(interleaved)==20 and interleaved==base
    exact = {seq for seq in interleaved if feasible(seq)}
    assert len(exact)==14 and exact==proofs.keys()
    for seq,x in proofs.items():
        assert len(x)==5 and min(x)>0
        vals = [sum(a*b for a,b in zip(ROWS[j],x)) for j in seq]
        assert all(a<b for a,b in zip(vals,vals[1:]))
    lines = Path(__file__).with_name('DTUOrder.md').read_text().splitlines()
    for i in range(1,8):
        result = []
        for orders in (interleaved,exact):
            valid = []
            for seq in permutations(sorted(set(ROWS)-{i})):
                n = sum(seq[:j]+(i,)+seq[j:] in orders for j in range(7))
                if n:
                    valid.append(n)
            stats = (len(valid),valid.count(1),max(valid))
            assert stats==study.summarize(orders,i)
            result.extend(stats)
        assert lines.count('| '+' | '.join(map(str,[i]+result))+' |')==1
    study.report()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
