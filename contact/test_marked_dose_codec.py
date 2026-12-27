"""Check rank coverage, suffix block boundaries and clipped queries."""
from random import Random
from marked_dose_codec import decode,encode,size
from marked_dose import descriptors,query


def invalid(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError(args)


def clip(n,x):
    return min(n,max(x,0))


def apply(n,v,a,w,c):
    for delta in (-a,n-w,w-n,c):
        v = clip(n,v+delta)
    return v


def main():
    for n in range(8):
        expected = set(descriptors(n))
        for k in range(size(n)):
            desc = decode(n,k)
            expected.remove(desc)
            assert encode(n,desc)==k
        assert not expected
        for k in range(size(n),1<<(size(n)-1).bit_length()):
            invalid(decode,n,k)
    rng = Random(271229)
    for n in (16,255,1023,65535):
        pos = n+1
        shapes = 1+sum(range(1,n+1))
        span = n+sum(i*(i-1) for i in range(1,n+1))
        for t in range(1,n+1):
            h = n+1-t
            width = t*(t*shapes+span)
            for k,desc in [(pos,(0,h,n,0,0)),(pos+width-1,(t-1,h,0,0,t-1))]:
                assert decode(n,k)==desc and encode(n,desc)==k
            pos += width
        assert pos==size(n)
        for k in (-1,pos,(1<<(pos-1).bit_length())-1):
            invalid(decode,n,k)
        for bad in [(0,0,0,0,0),(0,1,0,1,0),(0,n,n,0,1),(0,n,n,0,-1),(n+1,)]:
            invalid(encode,n,bad)
        for _ in range(512):
            k = rng.randrange(pos)
            desc = decode(n,k)
            assert encode(n,desc)==k
            if len(desc)==1:
                assert query(desc,n,n)==desc[0]
                continue
            c,h,w,a,s = desc
            p,b = max(0,-s),max(0,s)
            probes = [(rng.randrange(n+1),rng.randint(-n,n)) for _ in range(16)]
            for x in (0,a,a+w,n):
                first = b-apply(n,x,a,w,p)
                probes.extend((x,d) for d in (-n,n,first,first+1,first+h-1,first+h))
            for x,d in probes:
                truth = apply(n,clip(n,apply(n,x,a,w,p)+d),b,h,c)
                assert query(desc,x,d)==truth


if __name__=='__main__':
    main()
