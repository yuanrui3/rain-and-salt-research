from fractions import Fraction
from state_replay import pack,unpack,support,quantize

for width in (1,2):
    limit = 256**width-1
    assert quantize(.5,width)==(limit+1)//2
    for value in range(limit+1):
        x = value/limit
        assert quantize(x,width)==value==int(Fraction(x)*limit+Fraction(1,2))
for j in range(256):
    for fmt in ('J8','J16','G8'):
        data = pack(.5,support(j),j,fmt)
        f,g = unpack(data,fmt)
        assert pack(f,g if fmt!='G8' else support(j),j,fmt)==data
        assert data[0]==128 and (fmt!='J16' or data[1]==0)
        if fmt!='G8':
            assert g==support(j) and data[-1]==j
assert support(0)==support(1)==0 and support(255)==support(254)==1
assert support(11)!=support(12)
assert pack(.5,support(11),11,'G8')==pack(.5,support(12),12,'G8')
assert pack(.5,support(11),11,'J8')!=pack(.5,support(12),12,'J8')
print('All grid round trips, ties, support plateaus and distinct collisions passed.')
