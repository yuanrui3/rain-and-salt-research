from fractions import Fraction as F
assert __debug__
from cold import identify,cold_record
for U in (F(5,4),F(3,2),F(2)):
    r=cold_record(0,[(1,-F(1,2),(F(1,2),F(1,2))),(1,-F(1,2),(1,1))])
    got=identify((0,U),r)
    if U<F(3,2):assert got==None
    else:
        assert got[0]==(F(3,2),U)
        assert got[-1]==(1,1+(U-F(3,2))/4)
    print(U,got)
