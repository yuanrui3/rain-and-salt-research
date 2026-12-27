"""Check the entire equivalence relation on each reachable interval."""
from collections import Counter
from itertools import product
from pathlib import Path
import numpy as np
from test_transfer_panel import independent
from identity import make, words, read, WINDOWS, summarize, examples

PANEL = (0, 1, 4, 7, 11, 13)
EXPECTED = (
    ((33, 1), (31, 3), (23, 9)),
    ((33, 2), (23, 5), (18, 12)),
    ((32, 3), (21, 6), (19, 6)),
    ((23, 8), (16, 11), (14, 11)),
    ((33, 2), (27, 5), (22, 6)),
    ((27, 5), (19, 5), (15, 8)),
    ((31, 3), (26, 5), (23, 10)),
    ((25, 7), (21, 7), (16, 13)),
)


def reachable():
    states = {(0, 0, 0)}
    for _ in range(16):
        states = {(x+d, min(l, x+d), max(h, x+d))
                  for (x, l, h), d in product(states, (-1, 0, 1))}
    return {(h-l, l) for _, l, h in states}


def bag(items):
    return frozenset(Counter(items).items())


def partition(keys):
    groups = {}
    return tuple(groups.setdefault(key, j) for j, key in enumerate(keys))


def refine(fine, coarse):
    # Every fine class maps to exactly one coarse class.
    assert len(set(zip(fine, coarse))) == len(set(fine))


def validate(root):
    windows = reachable()
    assert windows == set(WINDOWS) and len(windows) == len(WINDOWS)
    checked = 0
    for seed in range(100, 104):
        codes = np.floor(independent(root, seed)*255+.5).astype(int)
        rows, _ = make(root, seed)
        np.testing.assert_array_equal(codes, rows)
        diffs = np.diff(codes, axis=1)
        tables = {k: words(rows, *k) for k in windows}
        if seed == 100:
            for fine, coarse, expected in [('labels', 'tracks', (-3, 6)),
                                           ('tracks', 'snapshots', (-16, 4))]:
                a, b, data = examples(tables, fine, coarse)
                assert (a, b) == expected and [r[0] for r in data] == [0, -1, -2]
                for t, x, y in data:
                    for d, series in ((a, x), (b, y)):
                        np.testing.assert_array_equal(diffs[list(PANEL), 127+d+t], series)
        stats = [[{} for _ in range(3)] for _ in range(2)]
        for w, lo in windows:
            positions = np.arange(111, 144)[:, None]+np.arange(lo, lo+w+1)
            for loss in (None, *PANEL):
                selected = [s for s in PANEL if s != loss]
                grid = diffs[selected][:, positions].transpose(1, 0, 2).tolist()
                oracle = [partition(tuple(map(tuple, x)) for x in grid),
                          partition(bag(map(tuple, x)) for x in grid),
                          partition(tuple(map(bag, zip(*x))) for x in grid)]
                refine(oracle[0], oracle[1])
                refine(oracle[1], oracle[2])
                if loss is None:
                    complete = oracle
                for k, mode in enumerate(('labels', 'tracks', 'snapshots')):
                    current = partition(read(z, loss, mode) for z in tables[w, lo])
                    assert current == oracle[k]
                    if k == 0:
                        refine(complete[k], current)
                    stats[int(loss is not None)][k][w, lo, loss] = len(set(current))
                    checked += 1
        for i, counts in enumerate(stats):
            assert tuple(map(summarize, counts)) == EXPECTED[2*(seed-100)+i]
            for m, (classes, span) in zip(counts, EXPECTED[2*(seed-100)+i]):
                assert min(n for (w, _, _), n in m.items() if w == 2) == classes
                assert 1+max(w for (w, _, _), n in m.items() if n < 33) == span
    print('PASS', len(windows), 'intervals and', checked, 'partitions')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
