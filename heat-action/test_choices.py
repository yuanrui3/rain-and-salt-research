"""Brute-force all grid partitions for invented one-key and multi-key cells."""
from itertools import combinations,product
from fractions import Fraction as Q
from random import Random
from choices import events,minimum,violations


def independent(source,m,s,mode):
    # Place every crossing strictly inside its cell, at a distinct fraction.
    rows = []
    for i,(j,f,t) in enumerate(source):
        x = (j+Q(i+1,len(source)+1))/m
        for action in range(1 if mode=='original' else 2):
            y = x-action*Q(s,m)
            if y>0:
                key = (f,t,action) if mode=='separate' else (f,t)
                rows.append((int(y*m),key))
    return sorted(rows)


def brute(rows,m):
    for k in range(m):
        for points in combinations(range(1,m),k):
            marked = {(sum(p<=r for p in points),key) for r,key in rows}
            if len(marked)==len(rows):
                return k
    return None


def test(source,m,s):
    counts = []
    for mode in ('original','separate','paired'):
        rows = events(source,m,s,mode)
        assert rows==independent(source,m,s,mode)
        opt = minimum(rows)
        n = brute(rows,m)
        if n is None:
            assert opt.obstruction and rows.count(opt.obstruction)>1
        else:
            assert opt.obstruction is None and len(opt.points)==len(opt.witnesses)==n
            assert violations(rows,opt.points)[1:]==(0,None)
            prev = 0
            for x,y,key in opt.witnesses:
                assert prev<x<=y and (x-1,key) in rows and (y,key) in rows
                prev = y
        counts.append(m if n is None else n)
    assert counts==sorted(counts)


count = 0
for m in range(2,8):
    for flags in product((0,1),repeat=m):
        for s in range(1,m):
            test([(i,2,7) for i,v in enumerate(flags) if v],m,s)
            count += 1
rng = Random(108)
for _ in range(300):
    m = rng.randrange(2,9)
    test([(rng.randrange(m),rng.randrange(2,5),rng.randrange(2))
          for _ in range(rng.randrange(12))],m,rng.randrange(1,m))
    count += 1
sample = [(1,2,3),(3,2,3)]
assert minimum(events(sample,5,2,'separate')).points==(3,)
assert minimum(events(sample,5,2,'paired')).obstruction==(1,(2,3))
assert violations(events(sample,5,2,'paired'),(3,))==(2,1,(0,(2,3),1,1))
for args in [([],3,0,'original'),([],3,1,'x'),([(3,2,3)],3,1,'paired')]:
    try:
        events(*args)
    except ValueError:
        continue
    raise AssertionError('Invalid event accepted')
print('PASS',count,'invented grids times three conditions, brute minima and obstruction')
