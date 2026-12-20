"""Independent solver checks using only small invented fields."""
from fractions import Fraction as Q
from itertools import combinations
import random
import unittest

from zone_box import extreme
from zone_check import diameter, vertices
from zones import intervals, status


class Checks(unittest.TestCase):
    def test_endpoints(self):
        self.assertEqual(intervals([0, 4, 6, 6], 6),
                         [(0, 4, False), (4, 6, False), (6, 6, True)])
        self.assertEqual(intervals([0, 2, 9], 4), [(0, 2, False), (2, 4, True)])

    def test_attainment(self):
        box = ((0, 2, False), (0, 4, True))
        self.assertEqual(status(box, (-2, 3)), 'limit')
        self.assertEqual(status(box, (1, -4)), 'attained')
        self.assertEqual(status(box, (0, 0)), 'attained')

    def test_sums(self):
        rows = [(2, 3), (4, 6)]
        self.assertEqual(vertices((1, 1), (1, 1), rows), Q(13, 9))
        self.assertEqual(vertices((1, 1), (1, 1), rows + [(4, 5)]), 0)

    def test_random(self):
        rng = random.Random(21)
        for _ in range(250):
            draw = lambda: (rng.randrange(7), rng.randrange(7))
            span, weight = draw(), draw()
            rows = [draw() for _ in range(rng.randrange(4))]
            self.assertEqual(extreme(span, weight, rows)[0], vertices(span, weight, rows))
            values = [list(draw())*2 for _ in range(1 + rng.randrange(9))]
            expected = max((sum((x-y)**2 for x, y in zip(a, b, strict=True))
                            for a, b in combinations(values, 2)), default=0)
            self.assertEqual(diameter(values), expected)


if __name__ == '__main__':
    unittest.main()
