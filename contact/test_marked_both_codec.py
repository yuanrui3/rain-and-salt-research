"""Check the three-response index against direct shifts and graph closure."""
from itertools import product
from random import Random
from marked_both_codec import encode,decode,query,total
from test_marked_both import graph


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError(args)


def short(n):
    found = set()
    for k in range(total(n)):
        rec = decode(n,k)
        assert encode(n,rec)==k
        found.add(tuple(zip(*(query(n,rec,x) for x in range(n+1)),strict=True)))
    assert found==graph(n) and len(found)==total(n)
    reject(decode,n,-1)
    for k in range(total(n),max(total(n)+1,1<<(total(n)-1).bit_length())):
        reject(decode,n,k)
    for bad in [('ramp',n,1,0,0,0),('ramp',n-1,1,2,1,0),
                ('ramp',n,0,3,0,0),('both',n),('minus',0,0),('plus',n,0)]:
        reject(encode,n,bad)


def boundaries(n):
    pos = n+1+2*n*(n+1)+n-1
    for w in range(n,0,-1):
        for l,r in product(range(3),repeat=2):
            if w+bool(l)+bool(r)>n:
                continue
            a0,c0 = int(l==1),int(l==2)
            a1,c1 = n-w-int(r==1),n-w-int(r==2)
            last = pos+(a1-a0+1)*(c1-c0+1)-1
            for k,a,c in [(pos,a0,c0),(last,a1,c1)]:
                rec = ('ramp',w,l,r,a,c)
                assert decode(n,k)==rec and encode(n,rec)==k
            pos = last+1
    assert pos==total(n)
    reject(decode,n,pos)


def shift(n,x,d):
    return min(n,max(0,x+d))


def run(n,x,stages):
    for s in stages:
        x = shift(n,x,s)
    return x


def ramp(n,a,w,c):
    return [-a,n-w,w-n,c]


def verify(n,rng):
    for k in rng.sample(range(total(n)),256):
        rec = decode(n,k)
        assert encode(n,rec)==k
        points = {0,n}
        if rec[0]=='ramp':
            _,w,l,r,a,c = rec
            pre = ramp(n,a-int(l==1),w+int(l==1)+int(r==1),int(l==2))
            post = ramp(n,int(l==1),w+int(l==2)+int(r==2),c-int(l==2))
            points.update((a,a+w))
        elif rec[0]=='none':
            pre,post = [],[-n,rec[1]]
        elif rec[0]=='both':
            pre,post = [-n,rec[1]],[]
        else:
            tag,c,t = rec
            pre = ramp(n,t-1,1,0) if t else [-n]
            post = ramp(n,int(t>0),1,c if tag=='plus' else n-c)
            if tag=='minus':
                pre,post = [-s for s in pre],[-s for s in post]
            points.add(t if tag=='plus' else n-t)
        xs = {x+d for x in points for d in (-1,0,1) if 0<=x+d<=n}
        xs.update(rng.randrange(n+1) for _ in range(16))
        for x in xs:
            assert query(n,rec,x)==tuple(run(n,x,pre+[d]+post) for d in (-1,0,1))


if __name__=='__main__':
    for n in range(11):
        short(n)
    rng = Random(271228)
    for n in (16,255,1023,65535):
        boundaries(n)
        verify(n,rng)
