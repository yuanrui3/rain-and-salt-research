"""Independent per-coordinate audit from exact brackets and symbol histories."""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q
from itertools import groupby
from struct import iter_unpack,pack


def translated(branch,cuts,steps,histories,m,s):
    if not 0<s<m or len(cuts)!=len(steps):
        raise ValueError('Invalid translation')
    shift = Q(s,m)
    lookup = {}
    for i,((lo,hi),step) in enumerate(zip(cuts,steps,strict=True),1):
        assert step and 0<lo<=hi<1
        if i>1:
            assert cuts[i-2][1]<lo
        for k,before,after in step:
            assert (k,i) not in lookup and before!=after
            lookup[k,i] = before,after
    output = []
    for k,row in enumerate(histories):
        assert row[0][0]==0
        left = row[0][1]
        start = left
        ends = [left,left]
        merged = []
        for (prev,x),(i,y) in zip(row,row[1:]):
            assert prev<i and lookup.pop((k,i))==(x,y)
            lo,hi = cuts[i-1]
            if hi<shift:
                start = y
                ends[1] = y
            elif lo<=shift:
                raise ArithmeticError('Uncertain symbol at input pulse')
            for action in (0,1):
                l,h = lo-shift*action,hi-shift*action
                if h<0:
                    continue
                rank = int(l*m)
                if not Q(rank,m)<l<=h<Q(rank+1,m):
                    raise ArithmeticError('Unresolved grid rank')
                assert x==ends[action]
                ends[action] = y
                merged.append((l,h,rank,action))
        ix = bisect_left(row,shift,lo=1,key=lambda v:cuts[v[0]-1][0])
        assert start==row[ix-1][1] and ends==[row[-1][1]]*2
        prev = 0
        for l,h,r,a in sorted(merged):
            if l<=prev:
                raise ArithmeticError('Overlapping paired switch enclosures')
            output.append((r,branch,k,a))
            prev = h
    assert not lookup
    return output


def regroup(data,mode):
    assert mode in ('paired','original','separate')
    return sorted((r,(f,k,a) if mode=='separate' else (f,k))
                  for r,f,k,a in data if mode!='original' or not a)


def verify(rows,plan,m):
    # Check dual witnesses by grouping keys first, independent of the sweep.
    bykey = sorted((key,cell) for cell,key in rows)
    if plan.obstruction is not None:
        cell,key = plan.obstruction
        assert bykey.count((key,cell))>=2
        assert not plan.points and not plan.witnesses
        return None
    points = plan.points
    assert len(points)==len(plan.witnesses)
    assert all(0<p<m for p in points) and tuple(sorted(set(points)))==points
    raw = b''.join(pack('<I',p) for p in points)
    got = tuple(v for v, in iter_unpack('<I',raw))
    assert got==points
    needed = set(plan.witnesses)
    prev = 0
    for l,r,key in plan.witnesses:
        assert prev<l<=r
        prev = r
    for key,group in groupby(bykey,key=lambda x:x[0]):
        last = None
        for _,cell in group:
            assert 0<=cell<m
            if last is not None:
                p = bisect_left(got,last+1)
                assert p<len(got) and got[p]<=cell
                needed.discard((last+1,cell,key))
            last = cell
    assert not needed
    return len(raw)


def recount(rows,points):
    # Move the interval pointer only when the next boundary is crossed.
    counter = Counter()
    index = 0
    first = None
    firstcell = {}
    for cell,key in sorted(rows):
        while index<len(points) and points[index]<=cell:
            index += 1
        entry = index,key
        counter[entry] += 1
        if counter[entry]==1:
            firstcell[entry] = cell
        elif counter[entry]==2:
            candidate = (index,key,firstcell[entry],cell)
            if first is None or candidate<first:
                first = candidate
    return max(counter.values(),default=0),sum(n>=2 for n in counter.values()),first
