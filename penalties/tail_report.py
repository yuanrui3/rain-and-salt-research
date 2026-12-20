"""Compare summaries on previously audited predictions. Never refit a deletion."""
from collections import Counter
from csv import DictReader
from fractions import Fraction as Q
from math import fsum, sqrt
from pathlib import Path

import influence
from tails import compare

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = ('ice', 'byte_rough', 'byte_normal', 'continuous_rough', 'continuous_normal')
EPS = Q(1, 10**9)


def rms(values):
    return sqrt(fsum(float(v)**2 for v in values)/len(values))


def original():
    folds, scores, images = influence.predictions()
    data = influence.collect(scores, images)
    with (ROOT/'deletion/scores.txt').open() as handle:
        raw = list(DictReader(handle, delimiter=' '))
    records = {(row['channel'], int(row['index'])): row for row in raw}
    assert len(raw) == len(records) == 820 and len(folds) == 164
    old = [s.split() for s in (ROOT/'penalties/influence.txt').read_text().splitlines()]
    for name in CHANNELS:
        arrays = []
        for arm in ('both', 'main'):
            vector = tuple(sqrt(e) for e in data[arm, name])
            full = rms(vector)
            for i, fold in enumerate(folds):
                row = records[name, i]
                assert int(row['fold']) == fold
                assert abs(full-float(row['all_'+arm])) <= 1e-12
                fixed = rms(vector[:i]+vector[i+1:])
                assert abs(fixed-float(row['fixed_'+arm])) <= 1e-12
            arrays.append(vector)
        signs = Counter(influence.direction(h-l) for h, l in zip(*arrays, strict=True))
        previous, = [r[2:] for r in old if r[:2] == ['pairs', name]]
        assert list(map(int, previous)) == [signs[c] for c in 'LTH']
        yield name, *arrays


def label(x):
    return 'positive' if x > EPS else 'negative' if x < -EPS else 'small' if x else 'zero'


def summarize(name, high, low):
    report = compare(high, low)
    gaps = report.gaps
    original_gap = rms(high)-rms(low)
    counts = Counter(map(label, gaps))
    print("channel", name, f"{original_gap:.14e}", label(original_gap),
          *(counts[c] for c in ("positive", "negative", "zero", "small")))
    for k, g in enumerate(gaps, 1):
        print("tail", name, k, f"{float(g):.14e}", label(g))
    for tag, fn in (("min", min), ("max", max)):
        i = gaps.index(fn(gaps))
        print("extreme", name, tag, i+1, f"{float(gaps[i]):.14e}")
    for tag, witness in (("high", report.high_worse), ("low", report.low_worse)):
        if witness is None:
            print("witness", name, tag, "none")
        else:
            k, t, diff = witness
            print("witness", name, tag, k, f"{float(t):.14e}", f"{float(diff):.14e}",
                  label(gaps[k-1]))


if __name__ == "__main__":
    for args in original():
        summarize(*args)
