"""Finite-sample separation check using arrival values, without fitting a forecast."""
from bisect import bisect_right
from itertools import combinations
from pathlib import Path
import json
import math

ROOT = Path(__file__).resolve().parents[1]


def arrivals(name):
    pairs = []
    with (ROOT/name).open() as source:
        for i in range(512):
            x, y = (json.loads(next(source)) for _ in range(2))
            assert x[:2] == y[:2] == [i, 'train']
            lo, hi = sorted((x[4][0][0], y[4][0][0]))
            assert 0 <= lo <= hi <= 1
            pairs.append((lo, hi))
    return pairs


def minimum(pairs):
    intervals = [(lo, hi) for lo, hi in pairs if lo < hi]
    cuts, witness = [], []
    for lo, hi in sorted(intervals, key=lambda z: z[1]):
        if not cuts or cuts[-1] <= lo:
            cuts.append(hi)
            witness.append((lo, hi))
    assert all(a[1] <= b[0] for a, b in combinations(witness, 2))
    assert all(bisect_right(cuts, lo) < bisect_right(cuts, hi) for lo, hi in intervals)
    # A separate longest disjoint chain, sorted by left endpoints.
    ordered = sorted(intervals)
    best = []
    for i, (lo, hi) in enumerate(ordered):
        best.append(1+max((best[j] for j in range(i) if ordered[j][1] <= lo), default=0))
    assert len(cuts) == max(best, default=0)
    return len(pairs)-len(intervals), len(cuts)


def small():
    fixtures = [(0, 1), (1, 2), (0, 2), (1, 3), (1, 3), (2, 2)]
    for n in range(len(fixtures)+1):
        for items in combinations(fixtures, n):
            ties, size = minimum(items)
            assert ties == sum(a == b for a, b in items)
            brute = min(k for k in range(4) for cuts in combinations((1, 2, 3), k)
                        if all(a == b or any(a < c <= b for c in cuts) for a, b in items))
            assert brute == size


if __name__ == '__main__':
    small()
    a, b = arrivals('finer.jsonl'), arrivals('pairs.jsonl')
    print('step pairs ties thresholds levels fixed_bits all_separated_by_256_levels')
    for label, pairs in [('2s', a), ('10s', b), ('union', a+b)]:
        ties, cuts = minimum(pairs)
        bits = cuts.bit_length()
        assert bits == math.ceil(math.log2(cuts+1))
        print(label, len(pairs), ties, cuts, cuts+1, bits, ties == 0 and cuts < 256)
