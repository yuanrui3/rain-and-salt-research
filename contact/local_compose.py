"""Exact table audit of two successive locally exceptional schedules."""
from collections import Counter
from itertools import product,combinations
from functools import lru_cache
from local_record import Record,check
from test_local_record import site,actual,realize


@lru_cache(None)
def families(n):
    return [actual(n,w) for k in range(5) for w in product((2,3),repeat=k)]


def minimum(n,tile):
    for k in range(len(tile)+1):
        for kept in combinations(tile,len(tile)-k):
            if any(group.issuperset(kept) for group in families(n)):
                return k
    raise AssertionError('empty')


def apply(n,ops):
    return tuple(tuple(x//q for x in range(n+1)) for q in ops)


def audit(r,n,tile):
    codes = tuple(site(row) for row in tile)
    assert tuple(realize(n,c) for c in codes)==tile
    try:
        data = r.encode(codes)
    except ValueError as exc:
        assert str(exc)=='incompatible'
        recovered = []
        for row in codes:
            raw = r.one.rank((row,)).to_bytes(r.one.bytes,'big')
            recovered.extend(r.one.decode(raw))
        assert tuple(realize(n,c) for c in recovered)==tile
        return False
    assert r.decode(data)==codes
    return True


def schedules(n,m):
    r = Record(n,m)
    rows = []
    for q,i,d in product((1,2,3),range(m),(1,2,3)):
        tile = apply(n,[d if j==i else q for j in range(m)])
        check(r,tuple(map(site,tile)))
        rows.append((i,tile))
    counts = Counter()
    for (i,a),(j,b) in product(rows,repeat=2):
        out = tuple(tuple(y[z] for z in x) for x,y in zip(a,b,strict=True))
        counts[out,i==j] += 1
    failures = same = same_fail = worst = 0
    for (out,fixed),num in counts.items():
        k = minimum(n,out)
        good = audit(r,n,out)
        assert good==(k<=1) and k<=2
        failures += num*(not good)
        same += num*fixed
        same_fail += num*(fixed and not good)
        worst = max(worst,k)
    assert sum(counts.values())==81*m*m and same==81*m and same_fail==0
    print(n,m,81*m*m,same,same_fail,failures,worst)


def main():
    print('cap sites pairs same same_fail rejected max_removals')
    for n,m in product(range(3,9),range(1,6)):
        schedules(n,m)
    for a,b in [((2,1,1,1),(1,2,1,1)),((2,1,1),(1,3,1))]:
        r = Record(255,len(a))
        x,y = apply(255,a),apply(255,b)
        assert audit(r,255,x) and audit(r,255,y)
        out = tuple(tuple(v[z] for z in u) for u,v in zip(x,y,strict=True))
        assert not audit(r,255,out)
        print('rejected byte strides',*(site(t)[0] for t in out))


if __name__=='__main__':
    main()
