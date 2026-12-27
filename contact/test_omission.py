"""Check changes in distinguishability via joint classes and multiplicities."""
from itertools import product
from pathlib import Path
import numpy as np
from omission import study
from test_identity import PANEL, independent, bag

EXPECTED = [
    [(0,0,0,0,18), (0,0,0,13,5), (0,0,0,12,6), (0,0,0,12,6)],
    [(12,12,0,18,0), (18,18,3,13,2), (15,15,0,17,1), (13,13,0,18,0)],
    [(12,12,3,12,3), (18,18,4,13,1), (18,18,2,11,5), (15,15,0,16,2)],
]


def keys(grid, mode):
    if mode == 0:
        return [tuple(map(tuple, sample)) for sample in grid]
    if mode == 1:
        return [bag(map(tuple, sample)) for sample in grid]
    return [tuple(map(bag, zip(*sample))) for sample in grid]


def audit(root):
    result = iter(study(root))
    for mode, name in enumerate(('labels', 'tracks', 'snapshots')):
        witness = None
        for phase in range(100, 104):
            table = np.diff(np.floor(255*independent(root, phase)+.5).astype(int), axis=1)
            totals = [0]*5
            for lo, site in product((-2, -1, 0), PANEL):
                samples = np.stack([table[list(PANEL), j+lo:j+lo+3] for j in range(111, 144)])
                full = keys(samples.tolist(), mode)
                fewer = keys(np.delete(samples, PANEL.index(site), axis=1).tolist(), mode)
                n, m = len(set(full)), len(set(fewer))
                joint = len(set(zip(full, fewer)))
                # Projecting a joint class onto either reading can only merge classes.
                for k, test in enumerate((joint > n, joint > max(n, m), m > n, m < n, m == n)):
                    totals[k] += test
                if m > n and witness is None:
                    pair = next((i-16, j-16) for i in range(33) for j in range(i+1, 33)
                                if full[i] == full[j] and fewer[i] != fewer[j])
                    witness = phase, lo, site, n, m, pair
                    for d in pair:
                        print(name, d, samples[d+16].T[::-1].tolist())
            assert tuple(totals) == EXPECTED[mode][phase-100]
            assert next(result) == (name, phase, tuple(totals))
        assert next(result) == (name, witness)
    assert next(result, None) is None
    print('PASS 216 comparisons')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).resolve().parents[1])
