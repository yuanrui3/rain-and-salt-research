"""Audit continuous ranks against complete curves and attainable cap transitions."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from random import Random
from yield_codec import count,encode,decode,merge
from yield_real import real_count


def signature(x,p,c):
    # Record the response on a complete grid of integer thresholds plus
    # every possible point where a segment can cross the cap.
    v = [sum(max(0,a-j) for a in x) for j in range(p+1)]
    boundary = next((i+Q(u-c,u-w) for i,(u,w) in enumerate(zip(v,v[1:]))
                     if u>=c>w),None)
    return tuple(min(z,c) for z in v),boundary


def check(n,p,c):
    by_curve = {}
    for x in combinations_with_replacement(range(p+1),n):
        key = signature(x,p,c)
        r = encode(x,p,c)
        assert by_curve.setdefault(key,r)==r
        y = decode(r,n,p,c)
        assert len(y)==n and signature(y,p,c)==key
    assert len(by_curve)==count(n,p,c)
    assert sorted(by_curve.values())==list(range(len(by_curve)))
    return len(by_curve)


classes = sum(check(n,p,c) for n in range(6) for p in range(6) for c in range(1,n*p+2))
assert classes==14173
rng = Random(704)
tests = 0
for c in (1,16,48,49,64,67,68,80000):
    total = count(32,255,c)
    assert total==real_count(32,255,c)
    for r in [0,total-1]+[rng.randrange(total) for _ in range(24)]:
        x = decode(r,32,255,c)
        assert encode(x,255,c)==r
        assert encode(tuple(reversed(x)),255,c)==r
        tests += 1
    for split in range(33):
        x = tuple(rng.randrange(256) for _ in range(32))
        parts = [(encode(a,255,c),len(a)) for a in (x[:split],x[split:])]
        rank,n = merge(*parts,255,c)
        assert n==32 and rank==encode(x,255,c)
        assert signature(x,255,c)==signature(decode(rank,n,255,c),255,c)
        tests += 1
    for invalid in (-1,total,False):
        try:
            decode(invalid,32,255,c)
        except ValueError:
            continue
        raise AssertionError('Invalid rank accepted')
print('PASS',classes,'continuous classes and',tests,'byte pressure ranks, joins and invalid ranks')

from yield_codec import pack,lookup
for cap,bits in ((64,36),(80000,142)):
    n,p = 32,255
    size = count(n,p,cap)
    ranks = [0,size-1]+[rng.randrange(size) for _ in range(30)]
    words = [decode(i,n,p,cap) for i in ranks]
    for length in (1,3,7,32):
        data = pack(words[:length],n,p,cap)
        assert len(data)==(bits*length+7)//8
        expected = sum(r<<(j*bits) for j,r in enumerate(ranks[:length]))
        assert expected==int.from_bytes(data,'little')
        for j,r in enumerate(ranks[:length]):
            assert lookup(data,j,length,n,p,cap)==words[j]
    # Incorrect stream length, a rank outside the alphabet and nonzero padding.
    for bad in (data[:-1],size.to_bytes((bits+7)//8,'little'),bytes([255])*((bits+7)//8)):
        try:
            lookup(bad,0,1,n,p,cap)
        except ValueError:
            continue
        raise AssertionError('Bad archive accepted')
assert pack([(),()],0,255,64)==b'' and lookup(b'',1,2,0,255,64)==()
print('PASS real-threshold streams at 36 and 142 bits, local reads, invalid ranks and padding')
