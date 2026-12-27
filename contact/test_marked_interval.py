"""Compare interval arithmetic with a probing merge and direct ordered replay."""
from random import Random
from marked_interval import lower,join
from marked_merge import apply,merge,decode,endpoint
from test_marked_merge import ordinary,closure,counts


def exhaustive(n):
    rows,marked = closure(n,1)
    flags = set()
    for row in rows:
        r = ordinary(row)
        for k in range(n+2):
            assert lower(n,r,k)==next((i for i,x in enumerate(row) if x>=k),n+1)
        for rank in range(len(marked)):
            rec = decode(n,rank)
            for x,y in [(rec,r),(r,rec)]:
                out = join(n,x,y)
                z,_ = merge(n,rank,r) if x==rec else merge(n,r,rank)
                assert decode(n,z)==out
                if out[1]==0:
                    flags.add(out[3:])
    assert (n+1,n+1) in flags
    if n:
        assert (0,n+1) in flags
    try:
        join(n,rec,rec)
    except ValueError:
        pass
    else:
        raise AssertionError('two markers accepted')
    print('pairs',n,2*len(rows)*len(marked))


def histories(n,rng):
    gone = initial = returned = 0
    for _ in range(512):
        rank = rng.randrange(counts(n)[1])
        rec = original = decode(n,rank)
        erased = rec[3]==rec[4]
        initial += erased
        before,after = [],[]
        for step in range(20):
            w = rng.randrange(n+1)
            r = (rng.randrange(n-w+1) if w else 0,w,rng.randrange(n-w+1))
            if rng.randrange(2):
                before.insert(0,r)
                rec = join(n,r,rec)
                rank,_ = merge(n,r,rank)
            else:
                after.append(r)
                rec = join(n,rec,r)
                rank,_ = merge(n,rank,r)
            assert rec==decode(n,rank)
            if erased and rec[3]<rec[4]:
                returned += 1
            erased = rec[3]==rec[4]
        gone += erased
        for x in [0,n]+[rng.randrange(n+1) for j in range(16)]:
            v = x
            for f in before:
                v = apply(f,v)
            a,b = endpoint(n,original,v)
            for f in after:
                a,b = apply(f,a),apply(f,b)
            assert (a,b)==endpoint(n,rec,x)
    assert returned==0
    print('histories',n,512,initial,gone,gone-initial,returned)


if __name__=='__main__':
    for n in range(9):
        exhaustive(n)
    rng = Random(271227)
    for n in (16,255,65535):
        histories(n,rng)
