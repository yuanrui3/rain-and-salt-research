"""Invented reports only. Exercise degenerate, overlapping and separated cases."""
from fractions import Fraction as Q
from itertools import product

from position_bounds import diameter
from position_elimination import project, width


def check(reports, expected=None):
    size, i, j, t, u, report = diameter(reports)
    assert 0 <= t <= 1 and 0 <= u <= 1
    assert size == abs(t-u) == width(reports)
    if expected is not None:
        assert size == expected
    for position, x in ((i, t), (j, u)):
        for (a, b, r), value in zip(reports[position], report, strict=True):
            assert abs(value - (a+b*x)) <= r


def test():
    # One known slope and a balanced footprint.
    check([[(0, 9-17*Q(9, 17), 0)]], 1)
    check([[(4, 8, 1)]], Q(1, 4))
    check([[(0, -4, 0)]], 0)
    a, b = [(0, 1, 0)], [(1, 1, 0)]
    assert project(a, b) == (1, 1)  # Single vertex t = 1, u = 0.
    assert project(a, [(2, 1, 0)]) is None
    check([a, b], 1)
    check([a+[(0, 0, 0)], b+[(1, 0, 0)]], 0)
    check([[(0, 0, 1)], [(2, 0, 1)]], 1)
    for v in ([], [[(0, 1, -1)]], [a, a+b]):
        try:
            diameter(v)
        except ValueError:
            continue
        raise AssertionError('invalid report accepted')
    rows = list(product((0, Q(1, 3)), (-2, 0, Q(1, 2)), (0, Q(1, 9))))
    for x, y in product(rows, repeat=2):
        check([[x], [y]])
        check([[x, y], [y, x]])
    print('PASS 288 paired controls and exact hand checks')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
