"""Check suffix histograms by scalar byte runs instead of signature dictionaries."""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from test_patch_refinement import scalar, transitions
from patch_refinement import fixture, family, forecast, load_model, endpoints, sweep
from patch_suffix import encode


def scan(old, other):
    hist = Counter()
    choices = 1
    for change, split in zip(old, other, strict=True):
        if change:
            hist[choices] += 1
            choices = 1
        elif split:
            choices += 1
    hist[choices] += 1
    return hist


def main():
    assert encode([1, 2, 1, 2, 1], [4, 4, 5, 4, 4]) == {2: 1, 1: 1}
    assert encode([0, 1, 2], [1, 1, 1]) == {1: 3}
    assert scan([0, 0, 1], [1, 1, 1]) == {3: 1, 1: 1}
    here = Path(__file__).resolve().parent
    rows = (here/'patch-refinement.txt').read_text().splitlines()[1:]
    expected = {tuple(r[:3]): list(map(int, r[3:])) for r in map(str.split, rows) if r[0] != 'tie'}
    model = load_model()
    bases = [scalar(model, mode, 100) for mode in ('reference', 'neural')]
    starts, _, events = fixture(model)
    counts = defaultdict(Counter)
    for i, (z, e) in enumerate(zip(starts, events['cold'], strict=True)):
        raw, gate = forecast(z, e, family(z))
        a, b, _ = endpoints(z, e)
        _, full = sweep(a, b)
        for sample, codes in [('grid', raw), ('sweep', full)]:
            ref, net = [transitions(codes, gate, base) for base in bases]
            for j, ch in enumerate(('rough', 'normal', 'joint')):
                x, y, pair = expected.pop((str(i), sample, ch))
                for mode, changes, target, n in [('reference', ref, net, x), ('neural', net, ref, y)]:
                    hist = scan(changes[j], target[j])
                    assert sum(hist.values()) == n
                    assert sum(k*v for k, v in hist.items()) == pair
                    counts[sample, ch, mode].update(hist)
    assert not expected
    for line in (here/'patch-suffix.txt').read_text().splitlines()[1:]:
        row = line.split()
        hist = counts.pop(tuple(row[:3]))
        assert dict(tuple(map(int, x.split('='))) for x in row[7:]) == hist
        total, split, largest, bits = map(int, row[3:7])
        assert total == sum(hist.values()) and split == total-hist[1]
        assert largest == max(hist) and 2**bits >= largest
        assert bits == 0 or 2**(bits-1) < largest
    assert not counts


if __name__ == '__main__':
    main()
