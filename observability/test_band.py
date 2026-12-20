"""Compare analytic support bounds against vertex enumeration on unit bins."""
from fractions import Fraction as Q
from itertools import product
from random import Random
import unittest

from band import bounds
from sampling import distance, partition
from test_sampling import sample, expand


def vertices(reference, lower, upper, first, second=None):
    # Expand each clock separately. Readings on different unit bins can vary freely.
    ref, x = expand(reference), expand(first)
    y = {} if second is None else expand(second)
    keys = sorted(set(ref) | set(x) | set(y))
    r = [ref[k] for k in keys]
    c = [x[k]-y.get(k, 0) for k in keys]
    values = []
    for corner in product((0, 1), repeat=len(r)):
        total = sum((v for v, take in zip(r, corner, strict=True) if take), Q(0))
        response = sum((v for v, take in zip(c, corner, strict=True) if take), Q(0))
        if lower <= total <= upper:
            values.append(response)
        # A vertex away from a cube corner lies on an edge and a band face.
        for i, bit in enumerate(corner):
            if bit or not r[i]:
                continue
            for target in (lower, upper):
                if total <= target <= total+r[i]:
                    values.append(response + c[i]*(target-total)/r[i])
    return min(values), max(values)


class Tests(unittest.TestCase):
    def test_average(self):
        a = sample(("a", 1, 1, 1))
        b = sample(("b", 1, 1, 1))
        ref = sample(("a", 1, 1, 1), ("b", 1, 1, 1))
        self.assertEqual(bounds(ref, Q(1, 10), Q(1, 10), a), (0, Q(1, 5)))
        self.assertEqual(bounds(ref, Q(1, 10), Q(1, 10), a, b), (-Q(1, 5), Q(1, 5)))
        self.assertEqual(bounds(ref, Q(1, 3), Q(3, 5), ref), (Q(1, 3), Q(3, 5)))
        self.assertEqual(bounds(ref, 0, 1, a, a), (0, 0))
        self.assertEqual(bounds(a, 0, 0, b), (0, 1))
        self.assertEqual(bounds(a, 1, 1, a, b), (0, 1))

    def test_clock(self):
        ref = sample(("a", 0, 3, 1))
        early = sample(("a", 0, 2, 1))
        late = sample(("a", 1, 3, 1))
        point = sample(("a", 1, 1, 1))
        for target in (early, late, point):
            self.assertEqual(bounds(ref, Q(1, 6), Q(5, 6), target, early),
                             vertices(ref, Q(1, 6), Q(5, 6), target, early))
        self.assertEqual(bounds(ref, 0, 0, point), (0, 1))
        self.assertEqual(bounds(ref, 0, 1, early, late), (-Q(1, 2), Q(1, 2)))
        self.assertEqual(bounds(ref, 0, Q(1, 6), early, late), (-Q(1, 4), Q(1, 4)))

    def test_invalid(self):
        a = sample(("a", 1, 1, 1))
        for lo, hi in ((0, 1.0), (True, 1), (0, 2), (-1, 0), (Q(2, 3), Q(1, 3))):
            self.assertRaises(ValueError, bounds, a, lo, hi, a)
        self.assertRaises(ValueError, bounds, a, 0, 1, sample())

    def test_vertices(self):
        rng = Random(635)
        def draw():
            taps = sorted({(rng.choice("ab"), *sorted(rng.choices(range(3), k=2)))
                           for _ in range(rng.randint(1, 3))})
            return sample(*[(*item, rng.randint(1, 9)) for item in taps])
        for _ in range(120):
            ref, a, b = draw(), draw(), draw()
            l, u = sorted(Q(rng.randint(0, 7), 7) for _ in range(2))
            self.assertEqual(list(map(sum, zip(*partition(ref, a, b), strict=True))), [1, 1, 1])
            for other in (None, b):
                self.assertEqual(bounds(ref, l, u, a, other), vertices(ref, l, u, a, other))
            tv = distance(a, b)
            self.assertEqual(bounds(ref, 0, 1, a, b), (-tv, tv))
            lo, hi = bounds(ref, l, u, a, b)
            self.assertEqual(bounds(ref, l, u, b, a), (-hi, -lo))


if __name__ == "__main__":
    unittest.main()
