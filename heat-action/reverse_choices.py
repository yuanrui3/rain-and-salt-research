"""Audit reported counts independently, sweeping whole cells from the warm end."""
from collections import defaultdict
from itertools import groupby
from bisect import bisect_left


def extract(branches,m,s):
    # Rebuild from the high side of each bracket in the per-time symbol list.
    cellmap = defaultdict(list)
    for f,(cuts,_,_,histories) in branches.items():
        for k,row in enumerate(histories):
            for i,symbol in row[1:]:
                lo,hi = cuts[i-1]
                r = (m*hi.numerator-1)//hi.denominator
                assert r<m*lo<=m*hi<r+1 and 0<=r<m
                cellmap[r].append((f,k,0))
                if hi*m>s:
                    cellmap[r-s].append((f,k,1))
    return sorted(cellmap.items(),reverse=True)


def reverse(cells,points,kind):
    # The longest feasible suffix must begin at or after the first offending
    # cell's upper boundary. Moving any last split down to that boundary
    # leaves a feasible prefix, proving the reverse rule by induction.
    assert kind in ('original','separate','paired')
    seen = set()
    records = 1
    clash = None
    counts = defaultdict(int)
    heads = {}
    for rank,triples in cells:
        if kind=='original':
            keys = [k[:2] for k in triples if k[2]==0]
        elif kind=='paired':
            keys = [k[:2] for k in triples]
        else:
            keys = triples
        chunk = set(keys)
        if len(chunk)!=len(keys):
            clash = rank,min(k for k,g in groupby(sorted(keys)) if len(list(g))>1)
        if not seen.isdisjoint(chunk):
            records += 1
            seen.clear()
        seen.update(chunk)
        i = bisect_left(points,rank+1)
        for key in keys:
            idx = i,key
            counts[idx] += 1
            heads[idx] = (rank,*heads.get(idx,())[:1])
    broken = [idx for idx in counts if counts[idx]>1]
    first = None
    if broken:
        item = min(broken)
        first = (*item,*heads[item])
    return (None if clash else records),clash,(max(counts.values(),default=0),len(broken),first)


def check_report(text,branches,points,m,s,capacity):
    cells = extract(branches,m,s)
    lines = text.splitlines()
    rows = [line for line in lines if line.startswith('|')][2:]
    details = [line for line in lines if line.startswith('First ') or 'condition fails at grid cell' in line]
    expected = []
    for kind,row in zip(('original','separate','paired'),rows,strict=True):
        n,bad,(worst,count,first) = reverse(cells,points,kind)
        if kind=='original':
            assert n==len(points)+1 and count==0
        if bad:
            assert kind=='paired'
            mid = 'infeasible | — | no'
            expected.append(f'The {kind} condition fails at grid cell {bad[0]} for key {bad[1]}. Two distinct changes cannot be separated there.')
        else:
            fits = 'no' if n>capacity else 'yes'
            mid = f'{n:,} | {4*n-4:,} | {fits}'
        assert row==f'| {kind} | {mid} | {worst} | {count:,} |'
        if first:
            i,key,a,b = first
            expected.append(f'First {kind} violation on the original grid in record {i}, key {key}, cells {a} and {b}.')
    assert details==expected
    original = set(points)
    upper = len(points)+1+sum(q>s and q-s not in original for q in points)
    line = f'Superimposing the original boundaries and their positive shifted copies yields {upper:,} records for the separate condition. The liquid capacity is {capacity:,} records with two bytes per cell.'
    assert [v for v in lines if v.startswith('Superimposing')]==[line]
    assert text.count('No shading errors were evaluated.')==1
