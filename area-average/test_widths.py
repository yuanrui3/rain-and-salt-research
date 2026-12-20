"""Independent dyadic and non-dyadic midpoint checks on invented surfaces."""
from fractions import Fraction as F
from itertools import product
import numpy as np

from widths import NAMES, models, direct, at


def test():
    rng = np.random.default_rng(111)
    n = 0
    for dim in (1,3):
        arrays = {k:rng.integers(0,100,(2,17,13,dim))/100. for k in NAMES}
        arrays['omitted'][1] = arrays['omitted'][0]
        gs,raw = models(arrays)
        for p,q in product((F(1,3),F(7,9),F(511,1024)),repeat=2):
            expected = direct(raw,p,q)
            for names,g in gs.items():
                assert expected[names] == at(g,p,q)
                n += 1
    print(f'PASS {n} additional exact synthetic gaps outside the five-width grid')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
