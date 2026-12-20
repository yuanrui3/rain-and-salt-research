"""Invented samples for the two-region diagnostic. No image inputs."""
from dataclasses import replace
from fractions import Fraction as Q
import random
import unittest

import numpy as np

from highlight import Frame, bright, compare, overlap, percentile
from interpolation import Window


def quantile(seq):
    ordered = sorted(map(Q, seq))
    pos = (len(ordered) - 1) * Q(95, 100)
    lo, hi = int(pos), -int(-pos // 1)
    return (1 - (pos - lo))*ordered[lo] + (pos - lo)*ordered[hi]


def oracle(a, b, observations):
    # Three observations at quarter intervals, two fitting frames.
    cut = quantile(a + b)
    pool = []
    for i, observed in enumerate(observations, 1):
        def blend(m, n):
            return [Q((n-m)*x + m*y, n) for x, y in zip(a, b, strict=True)]
        images = [blend(1, 2), a if i <= 2 else b, blend(i, 4)]
        def ids(values):
            return {j for j, x in enumerate(values) if x > cut}
        truth = ids(observed)
        row = []
        for image in images:
            predicted = ids(image)
            union = predicted | truth
            distance = Q(len(truth ^ predicted), len(union)) if union else None
            level = abs(quantile(image) - quantile(observed))
            mae = sum(abs(x-y) for x, y in zip(image, observed, strict=True)) / Q(len(image))
            row.append((distance, level, mae))
        pool.append(row)
    common = [k for k, row in enumerate(pool) if all(v[0] is not None for v in row)]
    def average(values):
        return sum(values)/len(values) if values else None
    for j in range(3):
        valid = [row[j][0] for row in pool if row[j][0] is not None]
        yield (cut, tuple(i+1 for i in common), len(valid), average(valid),
               average([pool[i][j][0] for i in common]),
               average([row[j][1] for row in pool]), average([row[j][2] for row in pool]))


def sequence(rows, start):
    ids = tuple(range(start, start + len(rows[0])))
    return {r: Frame(ids, row, len(ids)+2, {'edge': 2}, 1) for r, row in enumerate(rows)}


def trial(rows):
    return compare(Window(5, 1, 4, 0), range(5), sequence(rows, 0),
                   sequence([[7]]*5, 200), basis='rank', encoding='encoded')


class Checks(unittest.TestCase):
    def test_threshold(self):
        for values in ([3], [0, 1], [2]*20 + [3], [1, 1, 2, 4, 9], [.5, np.nextafter(.5, 1.)]):
            vector = np.array(values, dtype=float)
            cut = percentile(vector)
            self.assertEqual(cut, quantile(values))
            self.assertEqual(bright(vector, cut).tolist(), [Q(x) > cut for x in values])

    def test_masks(self):
        z, a, b = np.array([[0, 0], [0, 1], [1, 0]], dtype=bool)
        self.assertIsNone(overlap(z, z))
        self.assertEqual(overlap(z, a), 0)
        self.assertEqual(overlap(b, z), 0)
        self.assertEqual(overlap(a, b), 0)
        self.assertEqual(overlap(b, b), 1)

    def test_empty_and_unequal(self):
        result = trial([[0], [0], [0], [3], [4]])
        self.assertEqual(result['control']['common_count'], 0)
        for item in result['control']['methods'].values():
            self.assertEqual((item['empty'], item['scored']), (3, 0))
            self.assertIsNone(item['disagreement'])
            self.assertIsNone(item['common_disagreement'])
        subject = result['subject']
        self.assertEqual(subject['common_frames'], ())
        self.assertEqual(subject['methods']['nearest']['scored'], 1)
        self.assertEqual(subject['methods']['mean']['scored'], 0)
        self.assertIsNone(subject['methods']['nearest']['common_disagreement'])
        revised = trial([[0], [9], [0], [3], [4]])['subject']
        self.assertEqual(revised['threshold'], subject['threshold'])
        self.assertEqual(revised['common_frames'], (1,))
        self.assertEqual(revised['methods']['nearest']['scored'], 2)
        self.assertEqual(revised['coverage'][1], dict(total=3, retained=1, fraction=1/3,
                                                    excluded={'edge': 2}, clipped=1))

    def test_denominators(self):
        # The two empty observations contribute only to nearest's own score.
        pad = [10]*45
        a = [11, 0, 0, 0, 0] + pad
        b = [0, 15, 15, 11, 11] + pad
        z = [0]*5 + pad
        report = trial([a, z, z, b, b])['subject']
        self.assertEqual(Q(report['threshold']), Q(201, 20))
        self.assertEqual(report['common_frames'], (3,))
        for name, n, own, common in [('mean', 1, 1., 1.), ('nearest', 3, 2/3, 0.),
                                     ('linear', 1, .5, .5)]:
            item = report['methods'][name]
            self.assertEqual(item['scored'], n)
            self.assertAlmostEqual(item['disagreement'], own, places=14)
            self.assertEqual(item['common_disagreement'], common)

    def test_reference(self):
        rng = random.Random(229)
        for size in (1, 2, 5, 11, 21, 41):
            for _ in range(12):
                rows = [[rng.randrange(16) for _ in range(size)] for _ in range(5)]
                expected = oracle(rows[0], rows[-1], rows[1:4])
                report = trial(rows)['subject']
                losses = []
                for key, row in zip(('mean', 'nearest', 'linear'), expected, strict=True):
                    cut, shared, n, distance, both, p, mae = row
                    losses.append(mae)
                    # Every extra scored frame outside the common set has IoU zero.
                    if n:
                        self.assertEqual(n*(1-distance), len(shared)*(1-both) if shared else 0)
                    self.assertEqual(Q(report['threshold']), cut)
                    self.assertEqual(report['common_frames'], shared)
                    values = report['methods'][key]
                    self.assertEqual((values['scored'], values['empty']), (n, 3-n))
                    for k, x in [('disagreement', distance), ('common_disagreement', both),
                                 ('percentile_mae', p), ('intensity_mae', mae)]:
                        if x is None:
                            self.assertIsNone(values[k])
                        else:
                            self.assertAlmostEqual(values[k], float(x), places=12)
                self.assertAlmostEqual(report['difference'], float(losses[2]-min(losses[:2])),
                                       places=12)

    def test_bad_region(self):
        w = Window(7, 2, 5, 1)
        frames = {r: Frame((1, 2), [0, 1], 3, {'edge': 1}, 0) for r in w.fit + w.test}
        static = {r: replace(f, ids=(3, 4)) for r, f in frames.items()}
        def run(a, b, times=range(7), basis='rank'):
            return compare(w, times, a, b, basis=basis, encoding='linear')
        run(frames, static, [0, 2, 3, 4, 6, 8, 9], 'elapsed')
        for bad in (dict(ids=(2, 1)), dict(ids=(1, 1)), dict(ids=(1, None)), dict(ids=()),
                    dict(total=5), dict(excluded={'edge': -1}), dict(clipped=4),
                    dict(values=[np.inf, 1]), dict(values=np.ma.array([1, 2], mask=[1, 0]))):
            for rank in (0, 3, 6):
                with self.assertRaises(ValueError):
                    run({**frames, rank: replace(frames[rank], **bad)}, static)
        with self.assertRaises(ValueError):
            run(frames, frames)
        with self.assertRaises(ValueError):
            run(frames, {**static, 5: static[0]})
        with self.assertRaises(ValueError):
            run(frames, static, range(1, 8))


if __name__ == '__main__':
    unittest.main()
