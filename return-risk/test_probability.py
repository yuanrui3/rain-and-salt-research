from fractions import Fraction as Q
from probability import pack,read,weight

assert pack([1,2,3],4)==bytes([33,3])
assert pack([1,0,0,1,0,0,0,1,1],1)==bytes([137,1])
count = 0
for b in (1,4,8):
    m = 2**b-1
    for k in range(m):
        center = Q(2*k+1,2*m)
        l,r = Q(1,9),Q(7,9)
        x = l+center*(r-l)
        assert weight(l,r,x,x,b)==(center,k+1)
        try:
            weight(l,r,x-Q(1,10000),x,b)
        except ArithmeticError:
            pass
        else:
            raise AssertionError('Ambiguous tie accepted')
        count += 1
    for n in range(300):
        stream = [j%(m+1) for j in range(n)]
        buf = pack(stream,b)
        assert len(buf)==(n*b+7)//8 and read(buf,n,b)==stream
for data,n,b in [(bytes([128]),1,1),(bytes([32]),1,4),(bytes([1]),2,8)]:
    try:
        read(data,n,b)
    except ValueError:
        continue
    raise AssertionError('Malformed stream accepted')
print('PASS',count,'half ties and uncertain enclosures, 900 streams and corrupt padding')
