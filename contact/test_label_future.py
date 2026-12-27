"""Exhaustive small continuation partitions and marked responses."""
from itertools import product
from label_future import partitions,words,count,width_time
from test_marked import closure


def canonical(rows):
    unique = sorted(set(rows),key=rows.index)
    return tuple(unique.index(r) for r in rows)


def run(n):
    def clip(x):
        return max(0,min(n,x))
    def walk(x,path):
        for d in path:
            x = clip(x+d)
        return x
    depths = range(n+1)
    walks = [[tuple(walk(x,p) for m in range(h+1) for p in product((-1,1),repeat=m))
              for x in depths] for h in depths]
    if n<=2:
        ramps = list(closure(n,1)[0])
        groups = [ramps]
        for k in (1,2):
            groups.append([tuple(f[clip(x+d)] for x in row for d in range(-n,n+1))
                           for row in groups[-1] for f in ramps])
    for z in product(range(3),repeat=n+1):
        rows = []
        for h,(a,b) in enumerate(partitions(z)):
            rows.append(a)
            assert a==canonical([tuple(z[y] for y in path) for path in walks[h]])
            assert b==canonical([tuple(z[clip(x+d)] for d in range(-h,h+1)) for x in depths])
            assert len(set(b))<=len(set(a))
            if n<=2:
                for k,g in enumerate(groups):
                    assert len({tuple(a[y] for y in f) for f in g})==count(n,k,words(a))
        if len(set(z))==1:
            assert all(max(row)==0 for row in rows)
        else:
            assert max(rows[n-1])==n
            for k in (0,1,2,64):
                sizes = [count(n,k,words(row)) for row in rows]
                assert sizes==sorted(sizes)
                bits = [(x-1).bit_length() for x in sizes]
                assert width_time(rows,n,k)==bits.index(bits[-1])


if __name__=='__main__':
    for n in range(6):
        run(n)
    a,b = list(partitions('abaaaba'))[2]
    assert a[0]!=a[4] and b[0]==b[4]
