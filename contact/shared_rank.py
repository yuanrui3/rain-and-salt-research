"""Exact union ranks. A site is (stride, jumps, first input, floor)."""
from bisect import bisect_right
from random import Random
from shared_wash import base,classes,joint,width


class Tile:
    def __init__(self,n,m):
        if n<3 or m<1:
            raise ValueError('layout')
        self.n,self.m = n,m
        b = base(n)
        self.common = b
        self.sizes = classes(n)
        self.index = {}
        self.prefix = {0:[0,n+1,b]}
        for p,s in self.sizes.items():
            offsets = [0,n+1,b]
            w = 2
            while offsets[-1]<b+s:
                offsets.append(offsets[-1]+(n+1-w)*(n-(w-1)*p))
                w += 1
            assert offsets[-1]==b+s
            self.prefix[p] = offsets
        self.starts = [0]
        self.keys = [(0,m)]
        self.index[0,m] = 0
        total = b**m
        for p,s in sorted(self.sizes.items()):
            for i in range(m):
                self.keys.append((p,i))
                self.starts.append(total)
                self.index[p,i] = total
                total += b**i*s*(s+b)**(m-i-1)
        assert total==joint(n,m)
        self.total = total
        self.bytes = (width(total)+7)//8

    def radix(self,p,i,j):
        if j<i:
            return self.common,0
        if j==i:
            return self.sizes[p],self.common
        return self.sizes[p]+self.common,0

    def rank(self,rows):
        if len(rows)!=self.m:
            raise ValueError('length')
        p,i = next(((x[0],j) for j,x in enumerate(rows) if x[1]>=2),(0,self.m))
        if (p,i) not in self.index:
            raise ValueError('product')
        v = 0
        for j,(q,w,t,low) in enumerate(rows):
            if any(type(z)!=int for z in (q,w,t,low)):
                raise ValueError('integer')
            if not 0<=w<len(self.prefix[p])-1 or not 0<=low<=self.n-w:
                raise ValueError('height')
            if q!=(1 if w<2 else p) or (t!=0 if not w else not 1<=t<=self.n-(w-1)*q):
                raise ValueError('shape')
            code = self.prefix[p][w]+max(0,t-1)*(self.n+1-w)+low
            r,start = self.radix(p,i,j)
            assert start<=code<start+r
            v = v*r+code-start
        return self.index[p,i]+v

    def decode(self,data):
        if len(data)!=self.bytes:
            raise ValueError('length')
        v = int.from_bytes(data,'big')
        if v>=self.total:
            raise ValueError('rank')
        k = bisect_right(self.starts,v)-1
        p,i = self.keys[k]
        v -= self.starts[k]
        rows = []
        for j in reversed(range(self.m)):
            r,start = self.radix(p,i,j)
            v,c = divmod(v,r)
            c += start
            w = bisect_right(self.prefix[p],c)-1
            t,low = divmod(c-self.prefix[p][w],self.n+1-w)
            rows.append((p if w>=2 else 1,w,t+1 if w else 0,low))
        assert v==0
        return tuple(reversed(rows))


def main():
    rng = Random(731)
    print('sites bits bytes blocks')
    for m in (1,2,4,8,16,64):
        tile = Tile(255,m)
        def check(x):
            buf = x.to_bytes(tile.bytes,'big')
            assert tile.rank(tile.decode(buf))==x
        for a,b in zip(tile.starts,tile.starts[1:]+[tile.total],strict=True):
            for x in (a,b-1,(a+b-1)//2):
                check(x)
        for _ in range(128):
            check(rng.randrange(tile.total))
        print(m,width(tile.total),tile.bytes,len(tile.starts))


if __name__=='__main__':
    main()
