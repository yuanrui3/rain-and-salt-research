"""Check the interval sweep against expansion onto a unit grid."""
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as Q
from random import Random
import unittest

from sampling import Tap, Reading, Match, audit, distance


def sample(*taps):
    return Reading("run", "panel", "us", "water-fraction", tuple(Tap(*x) for x in taps))


def expand(reading):
    distribution = defaultdict(Q)
    total = sum(t.weight for t in reading.taps)
    for t in reading.taps:
        if t.start == t.stop:
            distribution[t.site, t.start, "point"] += Q(t.weight, total)
        else:
            for tick in range(t.start, t.stop):
                distribution[t.site, tick, "interval"] += Q(t.weight, total*(t.stop-t.start))
    return distribution


class Tests(unittest.TestCase):
    def setUp(self):
        self.ref = sample(("a", 0, 4, 1))
        self.row = Match("ob1", "pair", "test", self.ref, (("x", self.ref), ("y", self.ref)))

    def test_subdivision(self):
        a = sample(("a", 1, 4, 3), ("a", 0, 1, 1))
        b = sample(("a", 1, 4, 1), ("a", 0, 1, 1))
        self.assertEqual(distance(self.ref, a), 0)
        self.assertEqual(distance(self.ref, b), Q(1, 4))
        self.assertEqual(distance(self.ref, sample(("a", 2, 6, 4))), Q(1, 2))

    def test_points(self):
        for other in (sample(("a", 2, 2, 1)), sample(("a", 4, 7, 1)),
                      sample(("b", 0, 4, 1))):
            self.assertEqual(distance(self.ref, other), 1)
        narrow = sample(("a", 0, 10**15, 1))
        shifted = sample(("a", 1, 10**15+1, 1))
        self.assertEqual(distance(narrow, shifted), Q(1, 10**15))

    def test_joint_support(self):
        a = sample(("a", 0, 1, 1), ("b", 1, 2, 1))
        b = sample(("a", 1, 2, 1), ("b", 0, 1, 1))
        self.assertEqual(distance(a, b), 1)
        self.assertEqual(distance(a, sample(("a", 0, 2, 1), ("b", 0, 2, 1))), Q(1, 2))

    def test_direct(self):
        rng = Random(734)
        def draw():
            keys = sorted({(rng.choice("ab"), *sorted(rng.choices(range(-4, 6), k=2)))
                           for _ in range(rng.randint(1, 9))})
            return sample(*[(*k, rng.randint(1, 9)) for k in keys])
        for _ in range(500):
            a, b = draw(), draw()
            x, y = expand(a), expand(b)
            mass = sum(min(x[k], y[k]) for k in set(x) | set(y))
            self.assertEqual(distance(a, b), 1-mass)
            self.assertEqual(distance(b, a), 1-mass)

    def test_metadata(self):
        a = self.ref
        for key in ("run", "quantity", "surface", "clock"):
            self.assertRaises(ValueError, distance, a, replace(a, **{key: "other"}))
        for t in (("", 1, 1, 1), ("a", 1, 0, 1), ("a", 0, 1, 0), ("a", 0, 1, -2),
                  ("a", True, 1, 1), ("a", 0., 1, 1), ("a", 0, 1, float("nan"))):
            self.assertRaises(ValueError, distance, a, sample(t))
        self.assertRaises(ValueError, distance, a, sample())
        self.assertRaises(ValueError, distance, a, replace(a, taps=a.taps*2))

    def test_paired_runs(self):
        # Two different histories of one specimen must remain in a single split.
        second = replace(self.ref, run="run2")
        branch = Match("ob2", "pair", "test", second, (("x", second), ("y", second)))
        self.assertEqual(len(audit([self.row, branch])), 2)
        self.assertRaises(ValueError, audit, [self.row, replace(branch, split="fit")])
        self.assertRaises(ValueError, audit, [replace(branch, predictions=(("x", self.ref),))])
        self.assertRaises(ValueError, audit, [replace(branch, source_id="")])

    def test_grouping(self):
        row = self.row
        later = replace(row, source_id="ob2", predictions=(("y", self.ref),
                        ("x", sample(("a", 1, 5, 1)))))
        self.assertEqual(audit([row, later]), {"ob1": {"x": 0, "y": 0},
                                                "ob2": {"x": Q(1, 4), "y": 0}})
        for invalid in (row, replace(later, group="other"), replace(later, split="fit"),
                        replace(later, predictions=()), replace(later, split="train-validation"),
                        replace(later, predictions=later.predictions[:1]),
                        replace(later, predictions=later.predictions*2)):
            self.assertRaises(ValueError, audit, [row, invalid])
        self.assertRaises(ValueError, audit, [])


if __name__ == "__main__":
    unittest.main()
