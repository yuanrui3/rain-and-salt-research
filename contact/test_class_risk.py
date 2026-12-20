"""Small invented observation classes, independent of the contact replay."""
from fractions import Fraction as Q
import unittest
import numpy as np

from class_risk import measure, squared_distances


class Checks(unittest.TestCase):
    def check(self, values, labels, expected):
        self.assertEqual(measure(values, labels, squared_distances(values)), expected)

    def test_singleton(self):
        self.check([[[4]]], ['a'], (0, 0, None, 1))

    def test_clipping(self):
        values = np.array([[[max(0, 4-k) - max(0, 2-k)]] for k in range(5)])
        self.assertEqual(values.ravel().tolist(), [2, 2, 2, 1, 0])
        self.check(values, ['a', 'a', 'b', 'b', 'c'], (Q(1, 10), Q(1, 4), (2, 3), 3))

    def test_vector(self):
        self.check([[[0, 0, 0], [1, 2, 3]], [[1, 2, 2], [1, 2, 3]]],
                   [0, 0], (Q(9, 8), Q(9, 8), (0, 1), 0))

    def test_tie_across_groups(self):
        self.check([[[0]], [[1]], [[2]], [[3]]], [0, 1, 0, 1],
                   (1, 1, (0, 2), 0))

    def test_equal_target(self):
        self.check([[[.1]], [[.1]], [[.1]]], [1, 1, 0], (0, 0, None, 3))

    def test_invalid(self):
        for a in ([], [[1]], [[[np.inf]]], [[[np.nan]]]):
            with self.assertRaises(ValueError):
                squared_distances(a)
        with self.assertRaises(ValueError):
            measure([[[1]]], [], {})


if __name__ == '__main__':
    unittest.main()
