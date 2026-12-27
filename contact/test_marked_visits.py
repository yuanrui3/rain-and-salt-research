"""Reconstruct individual segment tables from joint outputs and query access."""
from itertools import product,combinations
from math import prod
from marked_visits import cost,extremes
from test_marked import closure


def lengths(k,cuts):
    return tuple(y-x for x,y in zip((0,*cuts),(*cuts,k+1),strict=True))


def tables(n,k,cuts):
    ordinary,_ = closure(n,1)
    rows = {tuple((y,) for y in f) for f in ordinary}
    for i in range(1,k+1):
        rows = {tuple((v if i in cuts else v[:-1])+(f[max(0,min(n,v[-1]+d))],)
                      for v in row for d in range(-n,n+1))
                for row in rows for f in ordinary}
    return rows


def audit(n,k,cuts):
    rows = tables(n,k,cuts)
    spans = lengths(k,cuts)
    assert len(rows)==cost(n,spans)
    target = [tables(n,m-1,()) for m in spans]
    recovered = set()
    for row in rows:
        def read(x,ds):
            i = x
            for d in ds:
                i = i*(2*n+1)+n+d
            return row[i]
        baseline = read(0,[0]*k)
        parts = []
        for j,(first,m) in enumerate(zip((0,*cuts),spans,strict=True)):
            segment = []
            for x in range(n+1):
                for ds in product(range(-n,n+1),repeat=m-1):
                    queries = [0]*k
                    if j:
                        queries[first-1] = x-baseline[j-1]
                    queries[first:first+m-1] = ds
                    segment.append((read(0 if j else x,queries)[j],))
            assert tuple(segment) in target[j]
            parts.append(tuple(segment))
        recovered.add(tuple(parts))
    assert len(recovered)==len(rows)==prod(map(len,target))


def main():
    for n in range(4):
        for k in range(4 if n<=2 else 3):
            for r in range(k+1):
                for cuts in combinations(range(1,k+1),r):
                    audit(n,k,cuts)
    for n in (1,2,16,255):
        for k in range(10):
            for r in range(k+1):
                paths = [lengths(k,cuts) for cuts in combinations(range(1,k+1),r)]
                options = [(cost(n,p),p) for p in paths]
                assert min(options)==extremes(n,k+1,r+1,False)
                assert min(options,key=lambda v:(-v[0],v[1]))==extremes(n,k+1,r+1,True)
    # Sum over width classes once per step, without using the two-count matrix.
    s = [1]+list(range(255,0,-1))
    values = {}
    for m in range(1,66):
        values[m] = sum((256-w)*v for w,v in enumerate(s))
        s = [1]+[sum(v*(511-w-h) for w,v in enumerate(s)) for h in range(1,256)]
    for r in (0,1,2,4,8,16,32,64):
        for high in (False,True):
            result,parts = extremes(255,65,r+1,high)
            assert sum(parts)==65 and len(parts)==r+1
            assert result==prod(values[m] for m in parts)


if __name__=='__main__':
    main()
