"""Independent small-box checks before generating any drying scenarios."""
from fractions import Fraction as F
from itertools import product
import unittest

from zone_box import extreme


class Checks(unittest.TestCase):
    def test_ranks(self):
        args = ((3, 4), (2, 1))
        self.assertEqual(extreme(*args, [(0, 0)])[0], 34)
        self.assertEqual(extreme(*args, [(1, 1), (3, 3)])[0], 27)
        self.assertEqual(extreme(*args, [(1, 1), (2, 1)])[0], 0)
        self.assertEqual(extreme((0, 4), (3, 0), [])[0], 0)
        self.assertEqual(extreme((0, 4), (0, 3), [(1, 0)])[0], 48)

    def test_grid(self):
        args = ((1, 1), (1, 1), [(2, 3)])
        self.assertEqual(extreme(*args, integer=True)[0], 0)
        self.assertEqual(extreme(*args)[0], F(13, 9))

    def test_upper_endpoint(self):
        # x in [0,3) and y fixed. The grid ends at 2. Continuous 3 is a limit.
        self.assertEqual(extreme((2, 0), (1, 0), [], True)[0], 4)
        self.assertEqual(extreme((3, 0), (1, 0), [])[0], 9)
        self.assertEqual(extreme((0, 0), (1, 0), [])[0], 0)

    def test_clipped_site(self):
        # Stamp and omission start at 5 and 2. Loss 2 clears only the latter.
        stamp = lambda u: max(0, 5-u)
        miss = lambda u: max(0, 2-u)
        contrast = lambda u: stamp(u) - miss(u)
        self.assertEqual([contrast(u) for u in range(6)], [3, 3, 3, 2, 1, 0])
        self.assertTrue(miss(1) > 0 and miss(2) == 0 and stamp(2) > 0)
        self.assertEqual(extreme((1, 0), (0, 0), [], True)[0], 0)
        self.assertEqual(extreme((2, 0), (1, 0), [], True)[0], (contrast(4)-contrast(2))**2)

    def test_continuous_oracle(self):
        for w, h, a, b in product(range(5), repeat=4):
            candidates = {(0, 0), (w, h)}
            if b:
                candidates.add((w, F(-a*w, b)))
            if a:
                candidates.add((F(-b*h, a), h))
            best = max(3*x*x + 2*y*y for x, y in candidates
                       if abs(x) <= w and abs(y) <= h and a*x + b*y == 0)
            self.assertEqual(extreme((w, h), (3, 2), iter([(a, b)]))[0], best)

    def test_integer_oracle(self):
        for w, h, a, b in product(range(5), repeat=4):
            possible = [3*x*x + 2*y*y for x in range(-w, w+1) for y in range(-h, h+1)
                        if a*x + b*y == 0]
            self.assertEqual(extreme((w, h), (3, 2), [(a, b)], True)[0], max(possible))


if __name__ == '__main__':
    unittest.main()
