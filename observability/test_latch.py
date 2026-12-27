"""Compare exact masks to a projection table and explicit deleted samples."""
from itertools import product
from latch import designs


def sequences(kind):
    for bits in product((0,1),repeat=12):
        if bits[-1]:
            continue
        edges = tuple(t for t in range(12) if bits[t]!=bits[t-1])
        if len(edges)==2 or (kind=='split' and len(edges)==4):
            yield edges,bits


def direct(kind,duration):
    rows = dict(sequences(kind))
    assert len(rows)==(561 if kind=='split' else 66)
    target = rows[(2,4)]
    valid = set()
    for mask in range(4096):
        times = tuple(t for t in range(12) if mask>>t&1)
        def project(row):
            return (sum(row) if duration else None,tuple(row[t] for t in times))
        if kind=='common':
            ok = len(set(map(project,rows.values())))==len(rows)
        else:
            key = project(target)
            ok = all(project(row)!=key for row in rows.values() if row!=target)
        if ok:
            valid.add(mask)
    return rows,valid


def audit():
    for kind,duration in product(('plan','common','split'),(False,True)):
        rows,valid = direct(kind,duration)
        for loss in (0,1):
            masks,bad = designs(kind,duration,loss)
            expected = valid if not loss else {m for m in valid if all((m&~(1<<t)) in valid for t in range(12))}
            assert masks==expected
            assert all((m|1<<t) in masks for m in masks for t in range(12))
            if bad:
                a,b = bad
                assert a!=b and (kind=='common' or a==(2,4))
                assert not duration or sum(rows[a])==sum(rows[b])
                assert sum(x!=y for x,y in zip(rows[a],rows[b]))<=loss
                print(kind,int(duration),loss,'impossible',a,b)
            else:
                n = min(map(int.bit_count,masks))
                best = [tuple(t for t in range(12) if m>>t&1) for m in masks if m.bit_count()==n]
                print(kind,int(duration),loss,n,len(best),min(best))


if __name__=='__main__':
    audit()
