"""Directional bounds without time reversal symmetry."""
from itertools import product
from visit_budget import N,controls,labels,matching,solve


def scores(x,y):
    a,b = x
    c,d = y
    return a*(d-b),(1-a)*(b-d),d*(a-c),(1-d)*(c-a)


def rectangle(k,sign):
    events = list(product(range(2),repeat=2))
    good = {(x,y) for x,y in product(events,repeat=2) if scores(x,y)[k]==sign}
    X,Y = map(set,zip(*good))
    assert good==set(product(X,Y))
    return X,Y


def report(check=None):
    f,_,_ = controls()
    regions = labels(f)
    for r in (4,8):
        moves = list(product(range(-r-1,r+2),repeat=2))
        for sign,name in [(1,'increase'),(-1,'decrease')]:
            lower = solve(regions,(1,int(sign<0)),(0,int(sign>0)),r,False)
            counts = []
            for k in range(4):
                X,Y = rectangle(k,sign)
                start,end = [{v for v,s in regions.items() if s&t} for t in (X,Y)]
                graph = {(i,j):[(i+a,j+b) for a,b in moves if (i+a,j+b) in end]
                         for i,j in sorted(start)}
                pairs,cover = matching(graph)
                if check:
                    check(f,regions,r,sign,k,start,end,pairs,cover,lower)
                counts.append(len(pairs))
            lo,hi = len(lower[0]),min(counts)
            assert lo<=hi
            flags = ['feasible' if lo*m>=N*N else 'excluded' if hi*m<N*N else 'open' for m in (20,10)]
            print(r,name,lo,*counts,hi,*flags)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
