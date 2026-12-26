"""Invented sites only."""
from math import nan, nextafter, inf
from cohort import split, direction


def test():
    # Retained error falls from 6 to 4. Original mean rises from 3 to 5.
    assert split([6, 0], [4, 6], [0, 1], [0]) == (1, -2, 3, 2, -1)
    assert split([0, 6], [6, 4], [0, 1], [1]) == (1, -2, 3, 2, -1)
    assert split([6, 0], [6, 0], [0, 1], [0]) == (3, 0, 3, 0, 3)
    assert split([6, 0], [4, 6], [0, 1], [0, 1]) == (2, 2, 0, 2, 0)
    assert direction(1e-12) == direction(-1e-12) == 'tie'
    assert direction(nextafter(1e-12, inf)) == 'up'
    assert direction(nextafter(-1e-12, -inf)) == 'down'
    for args in [([1], [0], [0], []), ([1,2], [0,0], [0], [1]),
                 ([1], [1,2], [0], [0]), ([nan], [0], [0], [0]),
                 ([0], [0], [-1], [-1]), ([0], [-1], [0], [0])]:
        try:
            split(*args)
        except ValueError:
            continue
        raise AssertionError(args)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
