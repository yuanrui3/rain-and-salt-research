"""Margins alone cannot establish cross-resolution agreement."""
from itertools import product
import numpy as np
from joint import direction, table, SIGNS


def check():
    boundary = 1e-12
    above = np.nextafter(boundary, np.inf)
    np.testing.assert_array_equal(direction(np.array([-above, -boundary, 0, boundary, above])),
                                  [-1, 0, 0, 0, 1])
    left = np.array([-1]*14 + [1]*8)
    totals = [8, 14, 0]
    # Same two margins, with all possible negative overlaps.
    for n in range(6, 15):
        right = np.roll(left, 14-n)
        result = table(left, right, totals, totals)
        assert result[1, 1] == n
        assert result[1, 0] == result[0, 1] == 14-n
        assert result[0, 0] == n-6
    # Asymmetric example including zero, exercising every cell and orientation.
    data = [pair for n, pair in enumerate(product(SIGNS, repeat=2), 1) for _ in range(n)]
    a, b = np.array(data).T
    counts = table(a, b, [6, 15, 24], [12, 15, 18])
    np.testing.assert_array_equal(counts.ravel(), np.arange(1, 10))
    for first, second in (([5, 16, 24], [12, 15, 18]), ([6, 15, 24], [12, 14, 19])):
        try:
            table(a, b, first, second)
        except AssertionError:
            continue
        raise AssertionError("Corrupt margin accepted")
    print("PASS threshold ties, all nine overlaps, orientation and two corrupt margins")


if __name__ == '__main__':
    check()
