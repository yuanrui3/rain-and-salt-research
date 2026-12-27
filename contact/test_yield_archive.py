"""Compare complete finite response sets and a second histogram count."""
from itertools import product,combinations_with_replacement
from random import Random
from math import comb
from pathlib import Path
from yield_archive import count,encode,decode,merge


def direct(seq,p,c):
    # Accumulate one tick at a time with explicit clipping.
    levels = [0]*(p+1)
    for x in seq:
        for t in range(x):
            levels[t] = min(c,levels[t]+x-t)
    return tuple(levels)


def exhaustive(n,p,c):
    seen = {}
    for x in combinations_with_replacement(range(p+1),n):
        y = direct(x,p,c)
        rank = encode(x,p,c)
        assert seen.setdefault(y,rank)==rank
        assert direct(decode(rank,n,p,c),p,c)==y
    assert len(seen)==count(n,p,c)
    assert sorted(seen.values())==list(range(len(seen)))
    return len(seen)


def independent(n,p,caps):
    # Insert each possible positive difference as a coin denomination,
    # tracking total and number of coins. Distinguish the first unclipped
    # threshold by whether replacing every spare slot can reach the cap.
    limit = max(caps)
    dp = [[0]*limit for _ in range(n+1)]
    dp[0][0] = 1
    totals = [0]*len(caps)
    for maximum in range(p+1):
        if maximum:
            for r in range(1,n+1):
                for d in range(maximum,limit):
                    dp[r][d] += dp[r-1][d-maximum]
        for j,cap in enumerate(caps):
            start = 0 if maximum==p else max(0,cap-n)
            totals[j] += sum(sum(row[start:cap]) for row in dp)
    return totals


classes = 0
for n,p in product(range(6),range(7)):
    for c in range(1,n*p+2):
        classes += exhaustive(n,p,c)
assert exhaustive(4,8,16)==434
a,b = (8,4,2,2),(8,3,3,2)
assert sum(a)==sum(b) and max(a)==max(b)
assert direct(a,8,32)[4]==direct(b,8,32)[4]==4
assert direct(a,8,32)[3]==6 and direct(b,8,32)[3]==5
assert direct((2,1,1),2,3)==direct((2,1,0),2,3)
assert [min(3,sum(max(0,x-.5) for x in s)) for s in ((2,1,1),(2,1,0))]==[2.5,2.]
print('PASS',classes,'exhaustive classes and two counterexamples')
caps = (1,16,48,49,64,67,68)
totals = independent(32,255,caps)
assert totals==[256,171489,187327047,222832309,2503522559,3919605065,4540978743]
assert totals==[count(32,255,c) for c in caps]
assert totals[-2]<2**32<totals[-1]
assert count(32,255,80000)==comb(287,32)
assert (comb(287,32)-1).bit_length()==142
rng = Random(2247)
tests = 0
for c in (*caps,80000):
    m = count(32,255,c)
    for rank in [0,m-1,*[rng.randrange(m) for _ in range(24)]]:
        x = decode(rank,32,255,c)
        assert encode(x,255,c)==rank
        assert all(0<=v<=255 for v in x) and len(x)==32
        tests += 1
    for i in range(33):
        x = tuple(rng.randrange(256) for _ in range(32))
        parts = x[:i],x[i:]
        windows = [(encode(s,255,c),len(s)) for s in parts]
        assert merge(*windows,255,c)==(encode(x,255,c),32)
        assert encode(tuple(reversed(x)),255,c)==encode(x,255,c)
        tests += 1
for c in (1,3,8,64):
    for n in range(4):
        for x in product(range(4),repeat=n):
            rank = encode(x,3,c)
            assert direct(decode(rank,n,3,c),3,c)==direct(x,3,c)
for call in (lambda:decode(-1,3,4,5),lambda:decode(count(3,4,5),3,4,5),
             lambda:decode(count(3,4,12),3,4,12),lambda:encode([True],4,2),
             lambda:encode([-1],4,2),lambda:encode([5],4,2),lambda:count(2,3,0)):
    try:
        call()
    except ValueError:
        continue
    raise AssertionError('Invalid input accepted')
print('PASS independent counts,',tests,'byte alphabet checks, complete split grid and invalid inputs')

doc = Path(__file__).with_name('YieldArchive.md').read_text()
table = [line for line in doc.splitlines() if line.startswith('| ')][2:]
for cap,n,row in zip(caps,totals,table,strict=True):
    assert row.startswith(f'| {cap} | {n:,} | {(n-1).bit_length()} |')
print('PASS seven integer table columns')
