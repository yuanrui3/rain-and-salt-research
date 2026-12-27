"""Verify the dense rank against independently reachable paired maps."""
from random import Random
from test_marked import closure
from marked_codec import start,decode,encode,endpoint,counts


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('invalid input accepted')


def main():
    for n in range(13):
        single,pairs = closure(n,1)
        seen = set()
        delayed = 0
        for f,g in pairs:
            rank = encode(n,(f,g))
            rec = decode(n,rank)
            assert all(endpoint(n,rec,i)==(f[i],g[i]) for i in range(n+1))
            delayed += g==tuple(min(x+1,n) for x in f)
            seen.add(rank)
        assert delayed==len(single)
        assert seen==set(range(len(pairs)))
        for k in range(len(pairs),1<<(len(pairs)-1).bit_length()):
            reject(decode,n,k)
        reject(decode,n,-1)
        reject(decode,n,len(pairs))
        reject(encode,n,((0,),()))
        if n:
            reject(encode,n,((1,)*(n+1),(0,)*(n+1)))
    for n in (16,255,1023,65535):
        pos = n+1+n*(n+1)
        for w in range(n,0,-1):
            d = n-w
            width = (1+2*d)**2-int(w+1==n)
            assert pos==start(n,d)
            assert decode(n,pos)==(0,w,0,0,w)
            assert decode(n,pos+width-1)==(d,w,d,0,n)
            pos += width
        assert pos==counts(n)[1]
        reject(decode,n,pos)
        reject(decode,n,(1<<(pos-1).bit_length())-1)
    rng = Random(271225)
    for rank in rng.sample(range(counts(255)[1]),256):
        rec = decode(255,rank)
        a,w,c,t,u = rec
        f,g = zip(*(endpoint(255,rec,x) for x in range(256)),strict=True)
        assert encode(255,(f,g))==rank
        if w:
            cut = int(t>0)
            pre = [min(w+cut,max(0,x-a+cut)) for x in range(256)]
            for branch,expected in enumerate((f,g)):
                assert tuple(c+min(w+int(u==256),max(0,min(255,z+branch)-cut)) for z in pre)==expected
        else:
            assert f==(c,)*256 and g==(c,)*t+(c+1,)*(256-t)


if __name__=='__main__':
    main()
