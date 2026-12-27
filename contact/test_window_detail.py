"""Check complete inverse images under the window summary."""
from collections import defaultdict
from itertools import product
from random import Random
from window_summary import pack,Window
from window_rank import load_patterns
from window_detail import encode,binary,decode,cardinality,free_count


def verify(flags,start):
    w,i,j = encode(flags,start)
    assert w==pack(start,flags)
    assert binary(w,i)==''.join('1' if x=='L' else '0' for x in flags)
    assert decode(w,j)==flags
    return w,i,j


def small(n):
    preimages = defaultdict(list)
    for symbols in product('LUC',repeat=n):
        w,i,j = verify(''.join(symbols),17)
        preimages[w].append((i,j))
    for w,records in preimages.items():
        assert sorted(j for i,j in records)==list(range(cardinality(w)))
        assert {i for i,j in records}==set(range(load_patterns(w)))
    assert sum(map(cardinality,preimages))==3**n


def large():
    w = Window(0,4000,554,1499,843,104,1507)
    assert free_count(w)==663 and (cardinality(w)-1).bit_length()==1110
    for j in (0,1,cardinality(w)//2,cardinality(w)-1):
        other,i,q = verify(decode(w,j),0)
        assert other==w and j==q
    for fn,i in ((binary,load_patterns(w)),(decode,cardinality(w)),(decode,-1),(binary,False)):
        try:
            fn(w,i)
        except ValueError:
            continue
        raise AssertionError('bad rank accepted')
    rng = Random(663)
    for n in (16,50,129,4000):
        for _ in range(5):
            verify(''.join(rng.choices('LUC',k=n)),20)


if __name__=='__main__':
    for n in range(1,9):
        small(n)
    large()
    print('PASS all 9,840 strings through eight ticks, complete inverse images, 20 random and four constructed long records')
