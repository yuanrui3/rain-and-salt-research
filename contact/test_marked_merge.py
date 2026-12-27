"""Check direct evaluation against every short marked chunk and both associations."""
from itertools import product
from random import Random
from marked_merge import merge,decode,endpoint,apply
from marked import counts
from test_marked import closure


def ordinary(row):
    c = row[0]
    w = row[-1]-c
    return (row.index(c+1)-1 if w else 0,w,c)


def pairs(n):
    singles,paired = closure(n,1)
    peak = 0
    for rank in range(len(paired)):
        rec = decode(n,rank)
        for row in singles:
            r = ordinary(row)
            for left in (False,True):
                out,k = merge(n,r,rank) if left else merge(n,rank,r)
                peak = max(peak,k)
                result = decode(n,out)
                for x in range(n+1):
                    want = endpoint(n,rec,row[x]) if left else tuple(row[y] for y in endpoint(n,rec,x))
                    assert endpoint(n,result,x)==want
                if r==(0,n,0):
                    assert out==rank
    assert peak<=2+n.bit_length()
    try:
        merge(n,0,0)
    except ValueError:
        pass
    else:
        raise AssertionError('two markers accepted')
    print('pairs',n,2*len(singles)*len(paired),peak,flush=True)


def triple(n,parts,xs):
    a,b,c = parts
    ab,i = merge(n,a,b)
    bc,j = merge(n,b,c)
    left,k = merge(n,ab,c)
    right,l = merge(n,a,bc)
    assert left==right and max(i,j,k,l)<=2+n.bit_length()
    rec = decode(n,left)
    for x in xs:
        lo = hi = x
        for r in parts:
            if type(r)==int:
                assert lo==hi
                lo,hi = endpoint(n,decode(n,r),lo)
            else:
                lo,hi = apply(r,lo),apply(r,hi)
        assert endpoint(n,rec,x)==(lo,hi)
    return max(i,j,k,l)


def main():
    for n in range(9):
        pairs(n)
    for n in range(5):
        rows,marked = closure(n,1)
        ramps = sorted(map(ordinary,rows))
        peak = 0
        for a,b,r in product(ramps,ramps,range(len(marked))):
            for parts in [(r,a,b),(a,r,b),(a,b,r)]:
                peak = max(peak,triple(n,parts,range(n+1)))
        print('triples',n,3*len(marked)*len(ramps)**2,peak,flush=True)
    rng = Random(271226)
    for n in (16,255,65535):
        peak = 0
        for _ in range(256):
            parts = []
            for j in range(2):
                w = rng.randrange(n+1)
                a = rng.randrange(n-w+1) if w else 0
                parts.append((a,w,rng.randrange(n-w+1)))
            parts.insert(rng.randrange(3),rng.randrange(counts(n)[1]))
            xs = [0,n]+[rng.randrange(n+1) for j in range(32)]
            peak = max(peak,triple(n,parts,xs))
        print('sample',n,256,peak)


if __name__=='__main__':
    main()
