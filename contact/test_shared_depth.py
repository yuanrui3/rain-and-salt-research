"""Invented mask patterns with redundant, missing and fractional readings."""
from fractions import Fraction as Q
from itertools import product
from shared_depth import identified, rank


def test():
    assert identified([], []) == (True, True, True)
    assert identified([], [(0, 0)]) == (True, True, True)
    assert identified([], [(0, 2)]) == (True, False, False)
    assert identified([], [(3, 2)]) == (False, False, True)
    assert identified([(1, 1)], [(0, 1), (1, 0)]) == (False, False, True)
    assert identified([(1, 1, 0)], [(1, 0), (1, 0), (0, 1)]) == (False, False, False)
    assert rank([(0, 1), (0, 2), (1, 0)], 2) == 2
    assert identified([(Q(1, 4), 1), (1, 4+Q(1, 10**30))],
                      [(0, 1), (1, 0)]) == (True, True, True)
    # Independent null-direction test on all subsets of two-dimensional rows.
    rows = [(1, 0), (0, 1), (1, 1), (2, 2), (1, -1)]
    tested = 0
    for take in product((0, 1), repeat=len(rows)):
        a = [r for r, flag in zip(rows, take, strict=True) if flag]
        moves = [(x, y) for x, y in product((-1, 0, 1), repeat=2)
                 if all(i*x+j*y == 0 for i, j in a)]
        for zones in product(((0, 0), (0, 1), (1, 0), (1, 1)), repeat=2):
            def fixed(h, include_shared):
                return all(not shift or not (one or (include_shared and both))
                           for shift, (one, both) in zip(h, zones, strict=True))
            d = [h for h in moves if fixed(h, False)]
            expected = (len(d) == len(moves), all(fixed(h, True) for h in moves),
                        all(fixed(h, True) for h in d))
            assert identified(a, zones) == expected
            tested += 1
    assert tested == 512
    print("Exact row criteria and 512 independent null-direction checks passed")


if __name__ == "__main__":
    test()
