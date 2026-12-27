"""Verify the phase report by independent reading sets and explicit covers."""
from pathlib import Path
from itertools import combinations
import numpy as np
from anchor_phase import phase_codes,reference


def edge_sets(q):
    maps = []
    for row in q.tolist():
        readings = {}
        for i,x in enumerate(row):
            for code in range(max(0,x-1),min(255,x+1)+1):
                assert readings.setdefault(code,i)==i
        maps.append(readings)
    for a,(x,y) in enumerate(reference.POINTS):
        for b in range(a+1,len(maps)):
            u,v = reference.POINTS[b]
            if abs(x-u)+abs(y-v)>2:
                continue
            assert (x+2*y-u-2*v)%5
            left,right = maps[a],maps[b]
            if any(left[k]!=right[k] for k in left.keys()&right.keys()):
                yield a,b,frozenset(i for i in range(17) if abs(q[a,i]-q[b,i])>=3)


def first_cover(rows):
    # Keep the inclusion-minimal constraints, then enumerate lists in order.
    small = []
    for row in sorted(set(rows)-{frozenset()},key=len):
        if not any(x<=row for x in small):
            small.append(row)
    for n in range(18):
        for choice in combinations(range(17),n):
            if all(not x.isdisjoint(choice) for x in small):
                assert all(not x or not x.isdisjoint(choice) for x in rows)
                return choice


def main():
    lines = iter(Path(__file__).with_name('anchor-phase.txt').read_text().splitlines()[1:])
    for mode in ('neural','reference'):
        combined = []
        unresolved = []
        for seed in range(100,133):
            q,diff = phase_codes(mode,seed)
            edges = list(edge_sets(q))
            rows = [v for _,_,v in edges]
            combined.extend(rows)
            residual = [(a,b) for a,b,v in edges if v.isdisjoint((5,13))]
            unresolved.append(len(residual))
            unique = set(rows)
            pairs = sum(all(not v.isdisjoint(p) for v in unique) for p in combinations(range(17),2))
            assert next(lines).split()==[mode,*map(str,[seed,diff,0,len(rows),len(residual),rows.count(frozenset()),pairs])]
        assert next(lines)==f'fixed_pass {mode} {unresolved.count(0)} label_pass 33'
        worst = next(lines).split()
        seed,num,a,b,i,j,*codes = map(int,worst[2:])
        assert seed==100+unresolved.index(max(unresolved)) and num==max(unresolved)
        q,_ = phase_codes(mode,seed)
        assert (a,b)==next((u,v) for u,v,s in edge_sets(q) if s.isdisjoint((5,13)))
        assert i!=j and codes[:6]==[*q[a,[5,13,i]],*q[b,[5,13,j]]]
        assert all(abs(x-z)<=1 for x,z in zip(codes[:6],codes[6:]*2,strict=True))
        best = first_cover(combined)
        assert len(best)>2 and not any(not x for x in combined)
        assert next(lines).split()==['pooled',mode,'0','0',*map(str,best)]
    assert not list(lines)
    print('PASS independent reading sets, first worst witnesses and minimal pooled covers')


if __name__=='__main__':
    main()
