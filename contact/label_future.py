"""Material equivalence after arbitrary versus monotone unit continuations."""
from statistics import median
from marked_material import labels,words,count,aggregate


def ids(seq):
    d = {}
    return tuple(d.setdefault(x,len(d)) for x in seq)


def partitions(z):
    all_moves = straight = ids(z)
    yield all_moves,straight
    left = right = all_moves
    for h in range(1,len(z)):
        left = left[:1]+left[:-1]
        right = right[1:]+right[-1:]
        straight = ids(zip(straight,left,right))
        a = all_moves
        all_moves = ids(zip(a,a[:1]+a[:-1],a[1:]+a[-1:]))
        yield all_moves,straight


def width_time(rows,n,k):
    target = (sum(aggregate(n,k))-1).bit_length()
    lo,hi = -1,len(rows)-1
    while hi-lo>1:
        m = (lo+hi)//2
        size = count(n,k,words(rows[m]))
        if (size-1).bit_length()==target:
            hi = m
        else:
            lo = m
    return hi


def site(z):
    n = len(z)-1
    rows = []
    first = None
    for h,(a,b) in enumerate(partitions(z)):
        if a!=b and first is None:
            first = h
        if not rows or max(rows[-1])<n:
            rows.append(a)
        if max(b)==n:
            assert a==b
            break
    assert max(rows[-1])==n and len(rows)<=n
    return len(rows)-1,width_time(rows,n,0),width_time(rows,n,64),first


def summary(xs):
    return (min(xs),median(xs),max(xs)) if xs else ('-','-','-')


def main():
    for mode in ('neural','reference'):
        for phase in (142,251):
            codes = labels(mode,phase)
            for name,sl in [('rough',slice(3,4)),('normal',slice(0,3)),('joint',slice(0,4))]:
                records = []
                for table in codes:
                    z = list(map(tuple,table[:,sl]))
                    if len(set(z))>1:
                        records.append(site(z))
                diff = [r[3] for r in records if r[3] is not None]
                print(mode,phase,name,len(codes)-len(records),
                      *(v for i in range(3) for v in summary([r[i] for r in records])),
                      *(sum(r[i]<r[0] for r in records) for i in (1,2)),
                      len(diff),*summary(diff),flush=True)


if __name__=='__main__':
    main()
