"""Exact table arithmetic and error witnesses on invented paths."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from layout import point,order,quantize,packed_bytes,active,convert,ideal,ONE,ZERO
from segments import check,index,stream


def reject(error,fn,*args):
    try:
        fn(*args)
    except error:
        return
    raise AssertionError('Invalid control accepted')


for p in range(1,7):
    m = 2**p-1
    for i in range(m):
        tie = Q(2*i+1,2*m)
        assert quantize(point(tie),p)==point(Q(i+1,m))
        assert quantize(point(tie-Q(1,10*m)),p)==point(Q(i,m))
        reject(ArithmeticError,quantize,(tie-Q(1,10*m),tie),p)
    assert quantize(ZERO,p)==ZERO and quantize(ONE,p)==ONE
    for n in range(1,21):
        byte_count = packed_bytes(n,p)
        assert (byte_count-1)*8<(2*n-1)*p<=byte_count*8

s = (Q(1,5),Q(1,4))
t = (Q(1,5),Q(1,4))
assert s is not t
reject(ArithmeticError,order,s,t)
reject(ArithmeticError,index([s]),t)
assert index([s])(s)==0
assert index([s],True)(s)==1
reject(ArithmeticError,index([s],True),t)
assert index([ZERO,ZERO,ONE],True)(ZERO)==2
check([s],[(s,ZERO),(ONE,ONE)])
reject(ValueError,active,[(ONE,ONE),(ZERO,ZERO)])
reject(ValueError,active,[(ZERO,ZERO)])
reject(ValueError,ideal,[s],[(0,(0,1),1)])
reject(ValueError,ideal,[s],[(0,(0,),0)])
reject(ValueError,point,0.5)

# Different times change once each. Hamming distance equals index distance.
cuts = [point(Q(i,100)) for i in (10,20,49,60,70)]
table = ideal(cuts,[(0,(1,1),2),(3,(4,4),5)])
assert table==[(cuts[2],point(Q(15,100))),(ONE,point(Q(65,100)))]
classify = index(cuts)
def worst(records):
    check(cuts,records)
    return max(abs(i-classify(records[j][1])) for _,_,i,j in stream(cuts,records))

assert worst(table)==1
assert worst(convert(table,None,4))==1
assert worst(convert(table,4,None))==2
assert worst(convert(table,4,4))==2
for gap in (Q(1,1000),Q(1,10**28)):
    for sign in (-1,1):
        changed = [(point(Q(49,100)+sign*gap),table[0][1]),table[1]]
        assert worst(changed)==2

# A bin of zero width at zero is reachable only if it is the first bin.
records = [(ZERO,ZERO),(ZERO,ONE),(ONE,ZERO),(ONE,ONE)]
assert active(records)==[0,2]
assert list(stream([],records))==[(ZERO,ZERO,0,0),(ZERO,ONE,0,2)]
assert len({records[i][1] for i in active(records)})==1

# Rational grid with every endpoint and every open interval represented.
grid = [point(Q(i,5)) for i in range(6)]
n = 0
for internal in combinations_with_replacement(grid,4):
    records = [(edge,ZERO) for edge in (*internal,ONE)]
    check(grid[1:-1],records)
    expected = set()
    for x in (Q(i,10) for i in range(11)):
        i = sum(c[0]<x for c in grid[1:-1])
        j = next(k for k,(e,_) in enumerate(records) if e[0]>=x)
        expected.add((i,j))
    assert {(i,j) for _,_,i,j in stream(grid[1:-1],records)}==expected
    n += 1
print(n,'right-closed tables verified, including duplicate and zero edges')
