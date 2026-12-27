"""Enumerative index of all bounded integer endpoint relations."""
from bisect import bisect_right
from itertools import product
from random import Random
from gap_chunk import canonical,extrema


class Index:
    def __init__(self,n):
        self.n = n
        self.start = [1]
        for p in range(n+1):
            self.start.append(self.start[-1]+(n+1-p)*self.prefix(p,n+1))
        self.count = self.start[-1]

    def prefix(self,p,k):
        # Sum (N+1-q)(min(p,q)+1)^2 for q below k.
        j = min(k,p)
        a = (self.n+2)*j*(j+1)*(2*j+1)//6-(j*(j+1)//2)**2
        return a+(p+1)**2*(k-j)*(2*self.n+3-j-k)//2

    def rank(self,z):
        if z is None:
            return 0
        a,b,c,d,e,f = z
        if not (0<=a<=b<=self.n and 0<=c<=d<=self.n and canonical(*z)==z):
            raise ValueError('noncanonical relation')
        p,q = b-a,d-c
        m = min(p,q)+1
        h = self.start[p]+(self.n+1-p)*self.prefix(p,q)
        return h+((a*(self.n+1-q)+c)*m+e-c+b)*m+d-a-f

    def decode(self,i):
        if type(i)!=int or not 0<=i<self.count:
            raise ValueError('index')
        if not i:
            return None
        p = bisect_right(self.start,i)-1
        i -= self.start[p]
        q,end = 0,self.n+1
        while end>q+1:
            k = (q+end)//2
            if (self.n+1-p)*self.prefix(p,k)<=i:
                q = k
            else:
                end = k
        i -= (self.n+1-p)*self.prefix(p,q)
        m = min(p,q)+1
        i,top = divmod(i,m)
        i,bottom = divmod(i,m)
        a,c = divmod(i,self.n+1-q)
        return a,a+p,c,c+q,c-a-p+bottom,c+q-a-top


def literal(n):
    points = list(product(range(n+1),repeat=2))
    spans = [(a,b) for a in range(n+1) for b in range(a,n+1)]
    cuts = [(a,b) for a in range(-n,n+1) for b in range(a,n+1)]
    observed = {None:set()}
    for (a,b),(c,d),(e,f) in product(spans,spans,cuts):
        pairs = {(x,y) for x,y in points if a<=x<=b and c<=y<=d and e<=y-x<=f}
        z = extrema(pairs)
        assert canonical(a,b,c,d,e,f)==z
        assert observed.setdefault(z,pairs)==pairs
    return observed


def main():
    rng = Random(619)
    print('cap relations bits naive checked')
    for n in (*range(6),16,255,1023,65535):
        index = Index(n)
        size = index.count
        for invalid in (-1,size,size+1):
            try:
                index.decode(invalid)
            except ValueError:
                continue
            raise AssertionError('invalid accepted')
        if n<=5:
            observed = literal(n)
            assert len(observed)==size
            assert {index.rank(z) for z in observed}==set(range(size))
            for z in observed:
                assert index.decode(index.rank(z))==z
            ids = range(size)
        else:
            ids = [0,1,size-1]+[rng.randrange(size) for _ in range(1024)]
        for i in ids:
            z = index.decode(i)
            assert index.rank(z)==i
            assert index.decode(index.rank(z))==z
        print(n,size,(size-1).bit_length(),4*n.bit_length()+2*(2*n).bit_length()+1,len(ids))


if __name__=='__main__':
    main()
