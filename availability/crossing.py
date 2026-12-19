"""Compute inclusion weights for all four-by-four anchors. No outcomes."""
from collections import Counter
from fractions import Fraction as F
from itertools import product

LEVELS = range(4)
CELLS = tuple(product(LEVELS, repeat=2))


def allocated(anchor, alternative):
    p, g = anchor
    q, h = alternative
    assert p != q and g != h
    return {(p, g): F(1, 16), (q, g): F(3, 16),
            (p, h): F(3, 16), (q, h): F(9, 16)}


def check(anchor):
    total, simple, hits = Counter(), Counter(), Counter()
    options = [(p, g) for p, g in CELLS if p != anchor[0] and g != anchor[1]]
    assert len(options) == 9
    for other in options:
        w = allocated(anchor, other)
        assert sum(w.values()) == 1
        total.update(w)
        simple.update({cell: F(1, 4) for cell in w})
        # Independent membership test for every cell, without the weights.
        for i, j in CELLS:
            if (i in (anchor[0], other[0])) and (j in (anchor[1], other[1])):
                hits[i, j] += 1
    assert Counter(hits.values()) == {9: 1, 3: 6, 1: 9}
    for cell in CELLS:
        inclusion = F(hits[cell], len(options))
        assert total[cell]/hits[cell] == 1/(16*inclusion)
        assert total[cell]/len(options) == F(1, 16)
        assert simple[cell]/len(options) == inclusion/4 != F(1, 16)
    return hits, total, simple


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for anchor in CELLS:
        hits, total, simple = check(anchor)
        if anchor == (0, 0):
            print('phase grid appearances weight_if_present expected weighted_as_equal')
            for cell in CELLS:
                print(*cell, hits[cell], total[cell]/hits[cell], total[cell]/9, simple[cell]/9)
    print('anchors', len(CELLS), 'draws', 9*len(CELLS), 'expected coefficients', len(CELLS)**2)
    print('PASS exact coefficient checks and equal-weight negative controls')


if __name__ == '__main__':
    run()
