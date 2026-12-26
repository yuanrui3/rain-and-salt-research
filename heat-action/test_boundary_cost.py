"""Count all tiny lists and compare two readers on constructed split points."""
from pathlib import Path
from itertools import combinations
from math import comb
from boundary_cost import cost,encode,decode,independent,report


def check(values,width,expected):
    n = len(values)
    data = encode(values,width)
    assert len(data)==expected
    assert decode(data,n,width)==list(independent(data,n,width))==values
    return data


seen = 0
for width in range(2,5):
    last = 2**width-1
    for n in range(1,last):
        low,minimum,packed,raw = cost(n+1,width)
        payloads = {check(list(x),width,packed) for x in combinations(range(1,last),n)}
        assert len(payloads)==comb(last-1,n)
        assert minimum==0 and len(payloads)==1 or 256**(minimum-1)<len(payloads)<=256**minimum
        seen += len(payloads)
for n in (2217,2780,7921):
    low,minimum,packed,raw = cost(n+1)
    assert low==32-(n-1).bit_length()
    assert packed==(n*(low+1)+(1<<(32-low))-1+7)//8
    possibilities = 1
    for j in range(1,n+1):
        possibilities = possibilities*(2**32-1-j)//j
    assert 256**(minimum-1)<possibilities<=256**minimum
    for values in (list(range(1,n+1)),list(range(2**32-1-n,2**32-1)),
                   [i*(2**32-1)//(n+1) for i in range(1,n+1)]):
        check(values,32,packed)
here = Path(__file__).resolve().parent
doc = (here/'BoundaryCost.md').read_text()
assert report((here/'Results.md').read_text()) in doc
assert '10,857 bytes' in doc and raw-packed==10857
print('PASS',seen,'tiny boundary lists, nine count-matched payloads and storage table')
