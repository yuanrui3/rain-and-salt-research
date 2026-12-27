"""Direct response sets, scalar rendering and suffix counts."""
from itertools import product
from math import floor
from anchor_action import scalar
from marked_material import labels,words,count,aggregate
from test_marked import closure


def suffix(z):
    active = [i for i in range(len(z)-1) if z[i]!=z[i+1]]
    prior = ()
    w = p = 0
    for i in sorted(active,key=lambda i:z[i:]):
        current = z[i:]
        common = 0
        for a,b in zip(current,prior):
            if a!=b:
                break
            common += 1
        for j in active:
            if j>=i and j+2-i>common:
                w += 1
                p += len(z)-1-j+i
        prior = current
    return len(set(z)),w,p


def small(n):
    single,_ = closure(n,1)
    tables = single
    for k in range(3):
        if k:
            tables = {tuple(g[max(0,min(n,y+d))] for y in f for d in range(-n,n+1))
                      for f in tables for g in single}
        for z in product(range(3),repeat=n+1):
            f = words(z)
            assert suffix(z)==f
            expected = {bytes(z[y] for y in row) for row in tables}
            assert len(expected)==count(n,k,f),(n,k,z)
        assert count(n,k,words(tuple(range(n+1))))==len(tables)==sum(aggregate(n,k))
        assert count(n,k,words((1,)*(n+1)))==1


def verify(mode,seed):
    codes = labels(mode,seed)
    for site,table in enumerate(codes):
        for depth,row in enumerate(table):
            values = scalar(mode,seed,site,16*depth/255)
            assert tuple(row)==tuple(floor((x if j==3 else (x+1)/2)*255+.5)
                                     for j,x in enumerate(values)),(mode,seed,site,depth)
        for sl in (slice(0,3),slice(3,4),slice(0,4)):
            z = [tuple(v) for v in table[:,sl]]
            assert words(z)==suffix(z)


if __name__=='__main__':
    for n in range(4):
        small(n)
    for mode,seed in product(('neural','reference'),(142,251)):
        verify(mode,seed)
