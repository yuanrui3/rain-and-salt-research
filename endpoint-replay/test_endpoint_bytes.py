from fractions import Fraction as F
from endpoint_bytes import M,CAP,encode,decode,save,restore

points = decode(encode([1,256,M-1]))
assert encode(points)==bytes.fromhex('01000000 00010000 feffffff')
for pts in ((), points,tuple(range(1,CAP))):
    assert decode(encode(pts))==pts
    assert save(pts,F(0))==bytes(2)
    assert restore(pts,save(pts,F(1)))[1]==1
for q in points:
    x = F(q,M)
    assert restore(points,save(points,x))[1]==x
    assert restore(points,save(points,x+F(1,M*M)))[0]==x
for fn,args in [(encode,([0],)),(encode,([M],)),(encode,([1,1],)),
                (encode,([4,3],)),(encode,(range(1,CAP+1),)),
                (decode,(bytes(3),)),(decode,(bytes(4),)),
                (restore,(points,bytes([4,0]))),(restore,(points,bytes(1))),
                (save,(points,.5)),(save,(points,F(-1)))]:
    try:
        fn(*args)
    except ValueError:
        continue
    raise AssertionError('Invalid input accepted')
print('PASS byte order, exact ties, endpoints, capacity and invalid inputs')
