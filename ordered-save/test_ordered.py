from itertools import combinations_with_replacement
from ordered import shape,encode,decode,independent

cases = 0
for width in (1,2,3,4):
    for n in range(1,min(2**width,5)+1):
        seen = set()
        for words in combinations_with_replacement(range(1<<width),n):
            data = encode(words,width)
            assert data not in seen
            seen.add(data)
            assert tuple(decode(data,n,width))==tuple(independent(data,n,width))==words
            cases += 1
for values in [[0],[2**32-1],[0,0,2**32-1,2**32-1]]:
    raw = encode(values,32)
    assert decode(raw,len(values),32)==list(independent(raw,len(values),32))==values
for f,args in [(encode,([3,2],2)),(encode,([4],2)),(decode,(bytes(1),1,2)),
               (decode,(bytes([255]),1,2)),(decode,(bytes([7]),2,1)),(decode,(bytes(2),1,2))]:
    try:
        f(*args)
    except ValueError:
        continue
    raise AssertionError('Invalid stream accepted')
print('PASS',cases,'invented ordered streams plus 32-bit extremes and malformed data')
