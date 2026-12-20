"""Compare the threshold interval with direct rounding at all corners."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product

from threshold_band import guaranteed, threshold_band


def direct(ranges, radius):
    return all((value + F(1, 2) - shift) // 1 == target
               for a, b, target in ranges
               for value in (a, b)
               for shift in (-radius, radius))


def test():
    half = F(1, 2)
    zero = F(0)
    tied = [(half, half, 1)]
    assert threshold_band(tied) == (-1, 0)
    assert guaranteed(tied, zero)
    assert not guaranteed([(half, half, 0)], zero)
    assert not guaranteed([(zero, F(1), 0)], zero)
    assert guaranteed([(F(3, 4), F(1), 1)], F(1, 4))
    assert not guaranteed([(F(1), F(5, 4), 1)], F(1, 4))
    cases = [(a, b, k)
             for a, b in combinations_with_replacement([F(i, 4) for i in range(7)], 2)
             for k in (0, 1)]
    count = passed = 0
    for left, right, radius in product(cases, cases, (zero, F(1, 8), F(1, 4), half)):
        ranges = [left, right]
        ok = guaranteed(ranges, radius)
        assert ok == direct(ranges, radius), (ranges, radius)
        passed += ok
        count += 1
    assert 0 < passed < count
    for ranges, radius in (([], zero), (iter([]), zero), (tied, -half), (tied, .5),
                           ([(half, zero, 1)], zero), ([(zero, half, 256)], zero),
                           ([(zero, .5, 1)], zero), ([(zero, half, True)], zero)):
        try:
            guaranteed(ranges, radius)
        except ValueError:
            continue
        raise AssertionError('invalid input accepted')
    print(f'PASS {count} common-threshold checks, {passed} guarantees and 8 rejections')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
