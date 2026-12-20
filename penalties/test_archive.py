"""No archive access. Enumerate invented exact energies and interval corners."""
from itertools import combinations, product
from math import isqrt

from archive import EPS, PAD, UNIT, gaps, label, limits, recover


def tests():
    assert limits('0') == (0, PAD)
    assert limits('1e-12') == (0, 2*PAD)
    assert limits('1.23e-1') == (123*UNIT//1000-PAD, 123*UNIT//1000+PAD)
    for bad in ('-1e-5', '1e-33'):
        try:
            limits(bad)
        except ValueError:
            continue
        raise AssertionError('unsupported precision accepted')

    assert label(2, (0, 0)) == 'zero'
    assert label(2, (0, 1)) == 'unresolved'
    assert label(2, (2*EPS, 3*EPS)) == 'unresolved'
    assert label(2, (-3*EPS, -2*EPS)) == 'unresolved'
    assert label(2, (-3*EPS, -2*EPS-1)) == 'negative'
    assert label(2, (2*EPS+1, 3*EPS)) == 'positive'

    for n, a, c in product(range(2, 7), range(10), range(10)):
        energy = n*a*a - (n-1)*c*c
        try:
            x, y = recover(n, (a, a), (c, c))
        except ValueError:
            assert energy < 0
            continue
        assert x*x <= energy <= y*y and y-x in (0, 1)
        assert (x == y) == (isqrt(energy)**2 == energy)

    vectors = list(product(range(4), repeat=3))
    for v in vectors:
        # Enclose exact full and omitted RMS values using only integer square roots.
        def enclose(values):
            m = isqrt(sum(x*x for x in values)//len(values))
            return m, m+1
        for i, value in enumerate(v):
            lo, hi = recover(3, enclose(v), enclose(v[:i]+v[i+1:]))
            assert lo <= value <= hi

    boxes = ((0, 0), (1, 3), (2, 2), (0, 4))
    for a, b, c, d in product(boxes, repeat=4):
        high, low = (a, b), (c, d)
        for k, bounds in enumerate(gaps(high, low), 1):
            changes = [max(map(sum, combinations(h, k))) - max(map(sum, combinations(l, k)))
                       for h in product(*high) for l in product(*low)]
            assert bounds == (min(changes), max(changes))
        assert list(gaps(high, low)) == list(gaps(high[::-1], low[::-1]))
    print('PASS invented RMS, endpoint, permutation and exhaustive corner tests')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    tests()
