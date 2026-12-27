"""Check nominal additive lighting with a common strictly increasing response."""
from itertools import permutations,product
from dtu_lights import PATTERNS

IDS = tuple(range(1,8))
LAMPS = {i:{j for j,b in enumerate(bits) if b=='1'} for i,bits in enumerate(PATTERNS,1)}


def nested(seq):
    return all(not LAMPS[i]>LAMPS[j] for k,i in enumerate(seq) for j in seq[k+1:])


def consistent(seq):
    return (seq.index(1)<seq.index(7))==(seq.index(2)<seq.index(6))


def census():
    orders = {seq for seq in permutations(IDS) if nested(seq)}
    allowed = {seq for seq in orders if consistent(seq)}
    witnesses = {}
    # Finite search supplies positive examples only. Nonappearance proves nothing.
    for bands in product(range(1,9),repeat=5):
        values = {i:sum(bands[j] for j in LAMPS[i]) for i in IDS}
        if len(set(values.values()))==7:
            seq = tuple(sorted(values,key=values.get))
            assert seq in allowed
            witnesses.setdefault(seq,bands)
            if len(witnesses)==len(allowed):
                break
    assert witnesses.keys()==allowed
    return orders,witnesses


def summarize(orders,i):
    groups = {}
    for seq in orders:
        key = tuple(j for j in seq if j!=i)
        groups.setdefault(key,set()).add(1+seq.index(i))
    return len(groups),sum(len(v)==1 for v in groups.values()),max(map(len,groups.values()))


def report():
    orders,witnesses = census()
    print('counts',len(orders),len(witnesses))
    for seq in sorted(witnesses):
        print(''.join(map(str,seq)),*witnesses[seq])
    for i in IDS:
        print(i,*summarize(orders,i),*summarize(witnesses,i))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
