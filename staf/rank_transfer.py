"""Exact template coverage after withholding one generating material."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from rank_time import panels
from rank_budget import data_for
from rank_gain_check import L,U,byte,cut
from rank_graph import SEVEN


def boxes(x):
    events = {L,U}
    for row in x:
        for z in row:
            events.update(cut(z,k) for k in range(byte(L*z)+1,byte(U*z)+1))
    return sorted({tuple((byte(g*a),byte(g*b)) for a,b in x) for g in events})


def feasible(x,v):
    lo,hi = L,F(2)
    for (a,b),k in zip(x,v,strict=True):
        lo = max(lo,F(2*k-1,510)/b)
        hi = min(hi,F(2*k+1,510)/a)
        if lo>U or lo>=hi:
            return False
    return True


def intersects(x,y):
    return all(a<=d and b>=c for (a,b),(c,d) in zip(x,y,strict=True))


def gap(x,bank):
    if not bank:
        return tuple(a for a,b in x)
    if any(all(c<=a and b<=d for (a,b),(c,d) in zip(x,y,strict=True)) for y in bank):
        return None
    a,b = x[0]
    cuts = {a}
    for y in bank:
        c,d = y[0]
        if a<c<=b:
            cuts.add(c)
        if a<=d<b:
            cuts.add(d+1)
    for k in sorted(cuts):
        tail = gap(x[1:],[y[1:] for y in bank if y[0][0]<=k<=y[0][1]])
        if tail is not None:
            return (k,)+tail
    return None


def subtract(x,y):
    if not intersects(x,y):
        yield x
        return
    mid = list(x)
    for p,(c,d) in enumerate(y):
        a,b = mid[p]
        if a<c:
            yield tuple(mid[:p]+[(a,c-1)]+mid[p+1:])
        if b>d:
            yield tuple(mid[:p]+[(d+1,b)]+mid[p+1:])
        mid[p] = max(a,c),min(b,d)


def missing(x,bank):
    left = [x]
    for y in reversed(bank):
        left = [q for item in left for q in subtract(item,y)]
        if not left:
            break
    return bool(left)


def toys():
    x = ((2,5),(0,3))
    both = [((1,3),(0,4)),((4,6),(0,3))]
    for bank in ([],both[:1],both[1:],both):
        assert (gap(x,bank) is None)==(len(bank)==2)==(not missing(x,bank))
    value = F(201,510)/U
    assert feasible([(value,value)],(101,))
    assert ((101,101),) in boxes([(value,value)])


def main():
    toys()
    raw = data_for(panels())
    values = {(h,i):tuple(map(tuple,raw[h,i,list(SEVEN)])) for h,i in product(range(2),range(480))}
    pieces = {k:boxes(v) for k,v in values.items()}
    pools = defaultdict(list)
    for (h,i),regions in pieces.items():
        for region in regions:
            pools[h,i//2%3,i%2].append((i,region))
    print('source bank scope guaranteed nominal first_failure')
    for m in (0,1):
        keys = [k for k in values if k[1]%2==m]
        assert len(keys)==480
        results = {}
        for h,i in keys:
            s = i//2%3
            actual = pieces[h,i]
            bounds = tuple((min(row[p][0] for row in actual),max(row[p][1] for row in actual))
                           for p in range(7))
            for mode in (0,1):
                opponents = pools[1-h,s,mode]
                for j,y in opponents:
                    if intersects(bounds,y):
                        assert not any(intersects(x,y) for x in actual)
            # Exact self-membership suffices for both the matched and complete banks.
            assert all((i,x) in pools[h,s,m] for x in actual)
            nominal = tuple(byte((a+b)/2) for a,b in values[h,i])
            assert feasible(values[h,i],nominal)
            candidates = [(j,y) for j,y in pools[h,s,1-m] if intersects(bounds,y)]
            for local in (True,False):
                bank = [y for j,y in candidates if not local or j==(i^1)]
                def supported(v):
                    idx = [i^1] if local else range(2*s+1-m,480,6)
                    return any(feasible(values[h,j],v) for j in idx)
                hit = supported(nominal)
                assert hit==any(all(a<=k<=b for (a,b),k in zip(y,nominal,strict=True)) for y in bank)
                failure = None
                for x in actual:
                    choices = [y for y in bank if intersects(x,y)]
                    v = gap(x,choices)
                    assert (v is not None)==missing(x,choices)
                    if v is not None:
                        assert feasible(values[h,i],v) and not supported(v)
                        failure = (h,i,*v)
                        break
                assert failure or hit
                results[h,i,local] = failure,hit
            for k in (0,1):
                a,b = [results[h,i,local][k] for local in (True,False)]
                if k==0:
                    assert not b or a
                else:
                    assert not a or b
        for local in (True,False):
            scope = 'same' if local else 'all'
            for name in ('matched','both'):
                print(m,name,scope,480,480,'none')
            rows = [results[h,i,local] for h,i in keys]
            failures = [v for v,hit in rows if v]
            print(m,'other',scope,480-len(failures),sum(hit for v,hit in rows),
                  *(failures[0] if failures else ['none']))


if __name__=='__main__':
    main()
