"""Compare independent exhaustive and envelope calculations with exact inputs."""
from fractions import Fraction as F
from math import inf
from random import Random
from scalar_bound import envelope, factor
from test_quantized import joint


def test():
    equal = (F(1,4),)*4
    assert envelope([(1,0),(1,-1),(2,-1),(3,-2)]) == [(0,1,0),(1,3,-2)]
    hump = (0,1,0)
    assert factor((F(1,2),)*2,(hump,hump),equal) == 128
    assert factor((F(1,4),)*2,(hump,hump),equal) == inf
    assert factor((F(1,4),)*2,((0,0,0),)*2,equal) == 0
    rng = Random(710)
    for n in (1,2,3,4):
        for trial in range(24):
            x = tuple(F(rng.randrange(8*n+1),8*n) for _ in range(2))
            tables = tuple(tuple(rng.randrange(-4,5) for _ in range(n+1)) for _ in x)
            raw = [rng.randrange(1,10) for _ in range(4)]
            w = tuple(F(i,sum(raw)) for i in raw)
            vectors = tuple(tuple((v,) for v in table) for table in tables)
            expected = joint(x*2,vectors*2,w)
            assert factor(x,tables,w) == expected
    ramp = tuple(F(i,255) for i in range(256))
    assert factor((ramp[128],)*2,(ramp,ramp),equal) == 64


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
