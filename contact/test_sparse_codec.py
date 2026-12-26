"""Check every short tuple and independently simulate two successive windows."""
from itertools import product, combinations
from sparse_codec import Sparse, location_rank, positions, compose
from recovery_window import size, index, decode, window

cases = 0
for m in range(1,8):
    for k in range((m+1)//2):
        for j in range(k+1):
            for r,loc in enumerate(combinations(range(m),j)):
                assert location_rank(m,loc)==r and tuple(positions(m,j,r))==loc
        for M in range(1,5):
            codec = Sparse(m,k,M)
            labels = set()
            for row in product(range(M),repeat=m):
                flag,r = codec.encode(row)
                assert codec.decode(flag,r)==row
                assert flag==(max(row.count(x) for x in row)>=m-k)
                if flag:
                    labels.add(r)
                cases += 1
            assert labels==set(range(codec.total))
            for args in [(True,codec.total),(False,M**m),(True,-1),(0,0)]:
                try:
                    codec.decode(*args)
                except ValueError:
                    continue
                raise AssertionError('Invalid rank accepted')

codec = Sparse(16,1,size(255))
def record(changes):
    return codec.encode(tuple(index(window(255,word)) for word in changes))

a = [(3,-2)]*16
b = [(-7,2)]*16
a[2] = (8,3,-2)
b[7] = (-7,6,2)
reset = [(255,)]*16
first,second = record(a),record(b)
both = compose(255,16,1,first,second)
assert first[0] and second[0] and not both[0]
assert codec.bits(True)==50 and codec.bits(False)==360
for i,r in enumerate(codec.decode(*both)):
    f = decode(255,r)
    for x in range(256):
        v = x
        for change in a[i]+b[i]:
            v = min(255,max(0,v+change))
        assert f(x)==v
assert compose(255,16,1,both,record(reset))==record(reset)
print(cases,'tuples passed. Two sparse windows required fallback, then merged after saturation.')

from sparse_codec import pack_records, unpack_records

for c in (codec,Sparse(1,0,1),Sparse(5,2,3),Sparse(7,2,7)):
    for n in range(9):
        for flags in product((False,True),repeat=n):
            records = [(flag,(c.total if flag else c.M**c.m)-1) for flag in flags]
            for aligned in (True,False):
                data = pack_records(c,records,aligned)
                assert unpack_records(c,data,n,aligned)==records
                # Independent layout by explicit binary strings in stream order.
                stream = ''
                for flag,r in records:
                    stream += format(2*r+int(flag),f'0{c.bits(flag)}b')[::-1]
                    if aligned:
                        stream += '0'*(-len(stream)%8)
                stream += '0'*(-len(stream)%8)
                assert ''.join(format(x,'08b')[::-1] for x in data)==stream
for aligned in (False,True):
    records = [first,second,both]
    data = pack_records(codec,records,aligned)
    assert unpack_records(codec,data,3,aligned)==records
    assert len(data)==(59 if aligned else 58)
    for bad in [data[:-1],data+b'\0']:
        try:
            unpack_records(codec,bad,3,aligned)
        except ValueError:
            continue
        raise AssertionError('Malformed stream accepted')
assert len(pack_records(codec,[first],True))==7
assert len(pack_records(codec,[both],True))==45
assert (359+7)//8==45
print('Dense and aligned byte streams agree with explicit bit layouts.')
