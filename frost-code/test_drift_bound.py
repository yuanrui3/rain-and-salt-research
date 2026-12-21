"""A sharp gap bound, with invented four-cell inputs only."""
from itertools import product
from math import hypot
from test_stream import encode, decode


def direction(value):
    return 'H' if value > 1e-9 else 'L' if value < -1e-9 else 'T'


def responses(row):
    a, b, c, d = row
    return a-b, c-d


def drift(row):
    left, right = responses(row)
    a, b, c, d = row
    assert left-right == (a-c)-(b-d)
    return abs(left-right)


def gap(main, both):
    return drift(both)-drift(main)


def check(original, changed):
    for x, y in zip(original, changed, strict=True):
        assert all(abs(i-j) <= 1 for i, j in zip(responses(x), responses(y)))
    assert abs(gap(*original)-gap(*changed)) <= 4


def verify_input(actual, expected, reconstructed):
    assert actual == expected
    assert reconstructed == [v-v%2 for v in expected]


def test():
    # Unit error on each signed response can move the gap by four units.
    original = ((3, 0, 0, 0), (5, 0, 0, 0))
    assert direction(gap(*original)) == 'H'
    for new, label in [(((4, 0, -1, 0), (4, 0, 1, 0)), 'L'),
                       (((4, 0, 0, 0), (4, 0, 0, 0)), 'T'),
                       (((4, 0, 1, 0), (5, 0, 1, 0)), 'H')]:
        check(original, new)
        assert direction(gap(*new)) == label
    assert direction(-1e-9) == direction(1e-9) == 'T'
    assert direction(1.001e-9) == 'H' and direction(-1.001e-9) == 'L'
    # Vector RMS on two sites. Enumerate all signed perturbation patterns.
    def rms(a, b):
        return hypot(a, b)/hypot(1, 1)
    base = rms(6, 6)-rms(1, 1)
    for a, b, c, d in product(range(-2, 3), repeat=4):
        moved = rms(6+a, 6+b)-rms(1+c, 1+d)
        assert abs(moved-base) <= 4+1e-12 and direction(moved) == 'H'
    # Low-bit deletion can hide both a changed byte and an order swap.
    values = [0, 1, 6, 7]
    decoded = decode(encode(values), 4)
    verify_input(values, values, decoded)
    for altered in ([1, 0, 6, 7], [0, 1, 6, 6]):
        assert decode(encode(altered), 4) == decoded
        try:
            verify_input(altered, values, decoded)
        except AssertionError:
            continue
        raise AssertionError('undetected branch error')
    print('PASS gap bound, tie, both directions, 625 perturbations and two hidden changes')


if __name__ == '__main__':
    test()
