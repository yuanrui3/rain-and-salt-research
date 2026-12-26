"""Compare the integer audit with exhaustive small tables and known byte cases."""
from fractions import Fraction as F
from itertools import product
from math import inf
from integer_bound import bounds
from scalar_bound import factor
from test_quantized import joint, local


def test():
    w = (F(1,4),)*4
    for table in product((-1,0,2),repeat=3):
        vectors = tuple((v,) for v in table)
        for anchors in [(F(0),F(1)), (F(1,4),F(1,2)), (F(1,7),F(5,8))]:
            exact, upper = bounds(anchors,table)
            assert exact == joint(anchors*2,(vectors,)*4,w)
            assert upper == 8*sum(local(x,vectors) for x in anchors)
            assert exact <= upper
    ramp = tuple(F(k,255) for k in range(256))
    assert bounds((ramp[128],)*2,ramp) == (64,64)
    assert bounds((F(7,10),F(0)),ramp) == (inf,inf)
    x = (F(3,20),F(9,20))
    zig = tuple(F((k*k+31*k)%101,101) for k in range(256))
    assert bounds(x,zig)[0] == factor(x,(zig,zig),w)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
