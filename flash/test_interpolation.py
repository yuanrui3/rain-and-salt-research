"""Tests on invented scalar samples. No images, external data or network."""
from fractions import Fraction as F
import random
import unittest

import numpy as np

from interpolation import Window

split = Window(30, 11, 19, 2)
FIT, TEST = split.fit, split.test
predict, schedule, score = split.predict, split.schedule, split.score


def reference(fit, test, times):
    # Use all fitting times to find the neighbours separately for each rank.
    totals = [F(0), F(0), F(0)]
    for r, truth in test.items():
        before = max(i for i in fit if times[i] < times[r])
        after = min(i for i in fit if times[i] > times[r])
        nearest = min(fit, key=lambda i: (abs(times[r] - times[i]), i))
        a, b = times[r] - times[before], times[after] - times[r]
        for j, value in enumerate(truth):
            fixed = F(sum(row[j] for row in fit.values()), len(fit))
            interp = F(b * fit[before][j] + a * fit[after][j], a+b)
            for k, v in enumerate((fixed, fit[nearest][j], interp)):
                totals[k] += abs(v - value) / F(len(truth) * len(test))
    return totals


class Checks(unittest.TestCase):
    def setUp(self):
        self.fit = {r: [0] for r in FIT}
        self.held = {r: [0] for r in TEST}

    def test_split(self):
        self.assertEqual(set(FIT) & set(TEST), set())
        self.assertEqual(set(range(30)) - set(FIT + TEST),
                         set(range(9, 11)) | set(range(19, 21)))
        self.assertEqual(TEST, tuple(range(11, 19)))
        for bad in (9, 11, 18, 20):
            with self.assertRaises(ValueError):
                score({**self.fit, bad: [123]}, self.held, range(30))
        del self.held[15]
        with self.assertRaises(ValueError):
            score(self.fit, self.held, range(30))

    def test_constant(self):
        result = score(self.fit, self.held, range(30))
        self.assertEqual((result.mean, result.nearest, result.linear, result.difference), (0,)*4)

    def test_fractional_constant(self):
        fit = {r: [.1, .7] for r in FIT}
        held = {r: [.1, .7] for r in TEST}
        result = score(fit, held, range(30))
        self.assertEqual((result.mean, result.nearest, result.linear, result.difference), (0,)*4)

    def test_oracle(self):
        rng = np.random.default_rng(140)
        clock = (10**18 + np.cumsum(rng.integers(1, 25, 30))).tolist()
        fit = {r: rng.integers(0, 256, 7).tolist() for r in reversed(FIT)}
        held = {r: rng.integers(0, 256, 7).tolist() for r in reversed(TEST)}
        expected = reference(fit, held, clock)
        got = score(fit, held, clock)
        for value, exact in zip((got.mean, got.nearest, got.linear), expected, strict=True):
            self.assertAlmostEqual(value, float(exact), places=12)
        self.assertAlmostEqual(got.difference, float(expected[2] - min(expected[:2])), places=12)
        self.assertEqual(got, score(fit, held, [3*(t-clock[0]) for t in clock]))

    def test_split_sweep(self):
        rng = random.Random(9913)
        trials = 0
        for count in range(5, 36):
            for buffer in range(4):
                for width in range(1, 7):
                    if count - 2*buffer - width < 2:
                        continue
                    start = rng.randint(buffer + 1, count - buffer - width - 1)
                    w = Window(count, start, start + width, buffer)
                    times = sorted(rng.sample(range(10000), count))
                    fit = {r: [rng.randrange(256) for _ in range(3)] for r in w.fit}
                    held = {r: [rng.randrange(256) for _ in range(3)] for r in w.test}
                    result = w.score(fit, held, times)
                    exact = reference(fit, held, times)
                    losses = result.mean, result.nearest, result.linear
                    for loss, expected in zip(losses, exact, strict=True):
                        self.assertLess(abs(loss - float(expected)), 1e-12)
                    trials += 1
        self.assertEqual(trials, 657)

    def test_linear_elapsed_time(self):
        t = [i*i for i in range(30)]
        fit = {r: [t[r]] for r in FIT}
        held = {r: [t[r]] for r in TEST}
        result = score(fit, held, t)
        self.assertAlmostEqual(result.linear, 0, places=10)
        self.assertLess(result.difference, 0)
        self.assertGreater(score(fit, held, range(30)).linear, 1)

    def test_window_control(self):
        # First half matches the mean, second half matches the nearest.
        # Selecting a different control per frame would falsely yield zero.
        fit = {i: [int(i >= 21) * 2] for i in FIT}
        held = {i: [1 if i < 15 else 2] for i in TEST}
        result = score(fit, held, range(30))
        self.assertEqual(result.mean, .5)
        self.assertEqual(result.nearest, .5)
        self.assertEqual(result.difference, result.linear - .5)
        self.assertGreater(score(fit, {i: [1] for i in TEST}, range(30)).difference, 0)
        self.assertGreater(score(fit, {i: [2*int(i >= 15)] for i in TEST}, range(30)).difference, 0)

    def test_exact_time_tie(self):
        t = [10**18 + i + int(i >= 16) for i in range(30)]
        self.assertEqual(schedule(t)[4], (8, .5))
        self.assertEqual(schedule(t)[5][0], 21)
        self.fit[21] = [2]
        rows = list(predict(self.fit, t))
        self.assertEqual((rows[4][2][0], rows[4][3][0]), (0, 1))

    def test_invalid_split(self):
        for spec in ((30, 3, 3, 0), (30, 1, 4, 1), (30, 11, 28, 2),
                     (30, 11, 19, -1), (30, 11.5, 19, 2)):
            with self.assertRaises(ValueError):
                Window(*spec)
        fit = self.fit.copy()
        del fit[0]
        fit[False] = [0]
        with self.assertRaises(ValueError):
            score(fit, self.held, range(30))

    def test_invalid(self):
        for clock in (range(29), list(range(29)) + [28], range(30, 0, -1), [True]*30):
            with self.assertRaises(ValueError):
                schedule(clock)
        with self.assertRaises(TypeError):
            schedule(np.arange(30, dtype=float))
        for bad in ([], [1, 2], [np.nan], [np.inf], [[1]], [1j]):
            with self.assertRaises(ValueError):
                score({**self.fit, 0: bad}, self.held, range(30))
            with self.assertRaises(ValueError):
                score(self.fit, {**self.held, 14: bad}, range(30))


if __name__ == '__main__':
    unittest.main()
