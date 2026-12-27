"""Cross-check ranks against shift tables and explicit clipped replay."""
from random import Random
from itertools import product
from marked_sequence_codec import aggregate,encode,decode,query
from test_marked import closure


def exhaustive(n,limit):
    ordinary,_ = closure(n,1)
    ramps = {f:(f.index(f[0]+1)-1 if f[-1]>f[0] else 0,f[-1]-f[0],f[0]) for f in ordinary}
    histories = {row:[r] for row,r in ramps.items()}
    for k in range(limit+1):
        if k:
            extended = {}
            for old,chunks in histories.items():
                for f,r in ramps.items():
                    row = tuple(f[max(0,min(n,v+d))] for v in old for d in range(-n,n+1))
                    prior = extended.setdefault(row,chunks+[r])
                    assert encode(n,prior)==encode(n,chunks+[r])
            histories = extended
        assert len(histories)==sum(aggregate(n,k))
        seen = set()
        for row,chunks in histories.items():
            rank = encode(n,chunks)
            rec = decode(n,k,rank)
            assert encode(n,rec)==rank
            assert row==tuple(query(rec,x,ds) for x in range(n+1)
                              for ds in product(range(-n,n+1),repeat=k))
            seen.add(rank)
        assert seen==set(range(len(histories)))


def clip(n,x):
    return max(0,min(n,x))


def direct(n,chunks,x,doses):
    for (a,w,c),d in zip(chunks,[0,*doses],strict=True):
        for shift in (d,-a,n-w,w-n,c):
            x = clip(n,x+shift)
    return x


def sampled(n,k,rng):
    count = sum(aggregate(n,k))
    for bad in (-1,count,True):
        try:
            decode(n,k,bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid index accepted')
    examples = []
    for rank in [0,count-1]+[rng.randrange(count) for _ in range(64)]:
        witness = decode(n,k,rank)
        assert encode(n,witness)==rank
        examples.append(witness)
    for j in range(64):
        chunks = []
        for i in range(k+1):
            w = rng.randrange(n+1)
            chunks.append((rng.randrange(n-w+1),w,rng.randrange(n-w+1)))
        if j%4==0:
            chunks[rng.randrange(k+1)] = (0,0,rng.randrange(n+1))
        if j%4==1:
            chunks[rng.randrange(k+1)] = (0,n,0)
        examples.append(chunks)
    for history in examples:
        rec = decode(n,k,encode(n,history))
        tests = [(0,[-n]*k),(n,[n]*k),(n//2,[0]*k)]
        tests.extend((rng.randrange(n+1),[rng.randint(-n,n) for _ in range(k)]) for _ in range(16))
        for x,ds in tests:
            assert query(rec,x,ds)==direct(n,history,x,ds)


if __name__=='__main__':
    for n in range(5):
        exhaustive(n,3 if n<=2 else 2)
    rng = Random(271230)
    for n,k in product((1,16,255,65535),(0,1,2,8,64)):
        sampled(n,k,rng)
