from fractions import Fraction as F
from heat_reserve import BASE,LEVELS,frozen,liquid,read

assert BASE==20289 and LEVELS==45247
radius = F(1,2*LEVELS)
assert radius*3600*8500/5243 < F(65,1000)
for value in range(65536):
    data = value.to_bytes(2,'big')
    pair,h = read(data)
    if value<BASE:
        assert h is None and frozen(*pair)==data
    else:
        i = value-BASE
        left,right = F(i,LEVELS),F(i+1,LEVELS)
        assert pair==(0,0) and h-left==right-h==radius
        assert liquid(h)==liquid(left)==data
        assert int.from_bytes(liquid(right),'big')==min(65535,value+1)
assert read(frozen(0,0))==((0,0),None)
assert read(liquid(0))==((0,0),radius)
for fn,x in [(liquid,-radius),(liquid,1+radius),(read,b''),(read,bytes(3))]:
    try:
        fn(x)
    except ValueError:
        continue
    raise AssertionError('Invalid value accepted')
print('All 65536 patterns, exact heat endpoints and timing inequality passed.')
