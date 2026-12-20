"""Check affine readout dominance and changing the orientation of the path."""
import random
from fractions import Fraction as Q

from position_bounds import diameter
from position_elimination import width


def models(rng):
    return [[(Q(rng.randint(-20,20),7), Q(rng.randint(-10,10),11), Q(rng.randint(0,9),13))
             for _ in range(2)] for _ in range(3)]


def test():
    rng = random.Random(81235)
    for _ in range(100):
        cases = models(rng)
        d, i, k, t, u, v = diameter(cases)
        assert width(cases) == d == abs(t-u)
        for r, z in ((i,t), (k,u)):
            assert all(abs(a+b*z-y) <= e for (a,b,e),y in zip(cases[r],v,strict=True))
        for c in (0,1):
            assert diameter([[row[c]] for row in cases])[0] >= d
        diff = [[(a-g,b-h,e+r)] for ((a,b,e),(g,h,r)) in cases]
        assert width(diff) >= d
        assert width([[(a+b,-b,r) for a,b,r in sample] for sample in cases]) == d
    print('PASS 100 rational two-reading controls')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
