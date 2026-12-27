"""Canonical index and two ranks for one unrestricted wash site."""
from random import Random
from shared_rank import Tile,width


def candidates(rows):
    counts = {}
    for p,w,_,_ in rows:
        if w>=2:
            counts[p] = counts.get(p,0)+1
    if len(counts)<=1:
        return list(range(len(rows)))
    if len(counts)>2:
        return []
    return [i for i,(p,w,_,_) in enumerate(rows) if w>=2 and counts[p]==1]


def read(tile,x):
    if tile is None:
        if x:
            raise ValueError('empty')
        return ()
    return tile.decode(x.to_bytes(tile.bytes,'big'))


class Record:
    def __init__(self,n,m):
        if m<1:
            raise ValueError('sites')
        self.m = m
        self.one = Tile(n,1)
        self.rest = Tile(n,m-1) if m>1 else None
        self.a = width(self.one.total)
        self.b = width(self.rest.total) if self.rest else 0
        self.bits = width(m)+self.a+self.b
        self.size = (self.bits+7)//8

    def merge(self,i,a,b):
        if not 0<=i<self.m:
            raise ValueError('index')
        other = read(self.rest,b)
        return other[:i]+read(self.one,a)+other[i:]

    def encode(self,rows):
        if len(rows)!=self.m:
            raise ValueError('length')
        positions = candidates(rows)
        if not positions:
            raise ValueError('incompatible')
        i = positions[0]
        a = self.one.rank((rows[i],))
        b = self.rest.rank(rows[:i]+rows[i+1:]) if self.rest else 0
        return (((i<<self.a)+a)<<self.b | b).to_bytes(self.size,'big')

    def decode(self,data):
        if len(data)!=self.size:
            raise ValueError('length')
        v = int.from_bytes(data,'big')
        if v>>self.bits:
            raise ValueError('padding')
        u,b = divmod(v,1<<self.b)
        i,a = divmod(u,1<<self.a)
        rows = self.merge(i,a,b)
        if candidates(rows)[0]!=i:
            raise ValueError('alias')
        return rows


def check(r,rows):
    data = r.encode(rows)
    recovered = r.decode(data)
    assert recovered==rows and r.encode(recovered)==data
    return data


def main():
    rng = Random(812)
    print('sites bits bytes ambiguous_of_64 changed_label')
    for m in (1,2,3,4,8,16,64):
        r = Record(255,m)
        check(r,((1,0,0,0),)*m)
        for i in range(m):
            rows = [(1,2,1,0)]*m
            rows[i] = (2,2,1,0)
            check(r,tuple(rows))
        ambiguous = changed = 0
        for _ in range(64):
            i = rng.randrange(m)
            a = rng.randrange(r.one.total)
            b = rng.randrange(r.rest.total if r.rest else 1)
            rows = r.merge(i,a,b)
            data = check(r,rows)
            options = []
            for j in range(m):
                left = rows[:j]+rows[j+1:]
                if len({p for p,w,_,_ in left if w>=2})<=1:
                    options.append(j)
            assert options==candidates(rows) and i in options
            assert int.from_bytes(data,'big')>>(r.a+r.b)==options[0]
            ambiguous += len(options)>1
            changed += options[0]!=i
        print(m,r.bits,r.size,ambiguous,changed)


if __name__=='__main__':
    main()
