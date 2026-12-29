"""Exact directory accounting only. No archive or performance claims."""
from itertools import product
assert __debug__
for liquid,widths,cap,k,n in [
    (2218,(45,58,58),119,17,8),
    (8082,(52,58,60),174,62,12),
    (30723,(60,58,63),59,75,12)]:
    counts=[x**32 for x in (liquid,20289,20289+liquid)]
    true=counts[:2]+[counts[2]-sum(counts[:2])]
    assert all(256**(w-1)<u<=r<=256**w for w,u,r in zip(widths,true,counts))
    assert sum(1+(r-1)//256**(w-1) for r,w in zip(counts,widths))==cap<256
    a,b,c=widths
    savings=sorted({i*(c-a)+j*(c-b) for i in range(17) for j in range(17-i)})
    totals={0}
    for _ in range(16):
        totals={x+w for x,w in product(totals,widths)}
    assert set(savings)=={16*c-x for x in totals}
    assert len(savings)==k and 256**(n-1)<k**15<=256**n
    expected={2218:(204,-4,-4),8082:(124,28,-4),30723:(44,76,-4)}
    assert tuple(4+16*c-(8+16*w) for w in widths)==expected[liquid]
    for s in (savings[:15],savings[-15:],savings[:1]*15,savings[-1:]*15):
        word=0
        for value in s:
            word=word*k+savings.index(value)
        payload=word.to_bytes(n,'big')
        code=int.from_bytes(payload,'big')
        for value in reversed(s):
            code,digit=divmod(code,k)
            assert savings[digit]==value
        assert code==0
    print(liquid,cap,k,n,4+n)
