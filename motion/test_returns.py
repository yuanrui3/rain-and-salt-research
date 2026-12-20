"""Invented visibility runs, identities, geometry and unequal track lengths."""
import unittest
from itertools import product

import numpy as np

from returns import reflect, summarize, tracks, validate
from turn import angle


class Checks(unittest.TestCase):
    def test_runs(self):
        masks = [[], [0], [0, 1], [], [0], [], [], [0], []]
        events, flip, flows = tracks(masks, 3, len(masks))
        self.assertEqual(flows, (4, 4))
        self.assertEqual(events['gap'].tolist(), [[0, 2, 4], [0, 4, 7]])
        self.assertEqual(events['adjacent'].tolist(), [[0, 1, 2]])
        self.assertEqual(np.argwhere(flip).tolist(), [[4, 0]])
        self.assertEqual(events['repeat'].shape, (0, 3))
        self.assertEqual(summarize(np.array([], int), np.array([]), 3),
                         (0, 0, (0, 1, 2), None, None))

    def test_return(self):
        masks = [[0], [0, 1], [], [0], [0, 1], [], [0]]
        events, flip, flows = tracks(masks, 3, 3)
        self.assertEqual(events['repeat'].tolist(), [[0, 0, 3], [1, 1, 4]])
        self.assertEqual(np.argwhere(flip).tolist(), [[3, 0], [4, 0], [4, 1]])
        self.assertEqual(flows, (4, 4))

    def test_faults(self):
        for ids in ([0, 0], [1, 0], [2], [-1], [0.5], [True]):
            with self.assertRaises(ValueError):
                tracks([ids], 2, 1)
        with self.assertRaises(ValueError):
            tracks([[0], [], [1]], 2, 2)
        for x in (0, .5, np.nan, np.inf):
            with self.assertRaises(ValueError):
                validate(np.array([[[x, 0., 0.]]]))

    def test_exhaustive(self):
        # Build maximal visible runs, then enumerate edges inside and across them.
        from itertools import groupby
        tested = 0
        for width in range(1, 9):
            for bits in product((0, 1), repeat=width):
                flags = bits*2 + bits[:1]
                frames = [[0] if b else [] for b in flags]
                events, flip, counts = tracks(frames, 1, width)
                runs = [[i for i, b in block] for key, block in
                        groupby(enumerate(flags), key=lambda x: x[1]) if key]
                within = [[0, a, b] for run in runs for a, b in zip(run, run[1:])]
                across = [[0, x[-1], y[0]] for x, y in zip(runs, runs[1:])]
                same = [[0, runs[0][0], runs[0][0]+width]] if runs else []
                self.assertEqual(events['adjacent'].tolist(), within)
                self.assertEqual(events['gap'].tolist(), across)
                self.assertEqual(events['repeat'].tolist(), same)
                self.assertEqual(counts, (len(runs)-flags[0], len(runs)-flags[-1]))
                self.assertEqual(np.flatnonzero(flip[:, 0]).tolist(),
                                 [i for run in runs[1::2] for i in run])
                tested += 1
        self.assertEqual(tested, 510)

    def test_minimal_links(self):
        # Each missing cross-run link permits a step that no other edge sees.
        masks = [[0], [0], [], [0], [], [0], [0], [], [0]]
        events, _, _ = tracks(masks, 1, len(masks))
        gaps = events['gap'].tolist()
        self.assertEqual(len(gaps), 3)
        for omitted in gaps:
            cut = omitted[2]
            normals = np.array([[0., 0., 1.] if i < cut else [.6, 0., .8]
                                for i in range(len(masks))])
            for edge in events['adjacent'].tolist() + gaps:
                _, a, b = edge
                self.assertEqual(bool(angle(normals[a:a+1], normals[b:b+1])[0] > 1e-9),
                                 edge == omitted)

    def test_weights(self):
        ids = np.array([0, 0, 2])
        self.assertEqual(summarize(ids, np.array([1., 3., 8.]), 4),
                         (3, 2, (1, 3), 5., 8.))

    def test_flip(self):
        v = np.array([[[.6, 0., .8], [0., 0., 1.]]])
        g = np.array([[[0., 0., 1.]]*2])
        changed = reflect(v, g, np.array([[True, True]]))
        np.testing.assert_allclose(changed, [[[-.6, 0, .8], [0, 0, 1]]])
        np.testing.assert_allclose(angle(v[0], changed[0]),
                                   [2*np.degrees(np.arctan(.75)), 0.], atol=1e-9, rtol=0)


if __name__ == '__main__':
    unittest.main()
