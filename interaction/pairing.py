"""Audit within-preparation core reassignment. Source and analysis in Pairing.md."""
import csv
from fractions import Fraction
from itertools import product
from pathlib import Path


def read():
    with Path(__file__).with_name("cores.csv").open(encoding="ascii", newline="") as fp:
        source = csv.reader(fp)
        assert next(source) == ["core", "heating_minutes", "wet_e4", "frozen_e4", "printed_delta_e4"]
        rows = [tuple(map(int, row)) for row in source]
    assert [r[0] for r in rows] == list(range(1, 13))
    assert len({r[1] for r in rows}) == 6
    for core, minutes, wet, frozen, printed in rows:
        assert minutes > 0 and 0 <= min(wet, frozen) <= max(wet, frozen) <= 10000
        if frozen - wet != printed:
            print("difference column mismatch", core, "printed", printed, "computed", frozen - wet)
    pairs = list(zip(rows[::2], rows[1::2]))
    assert all(a[1] == b[1] for a, b in pairs)
    return pairs


def metrics(d):
    return (sum(d), sum(map(abs, d)), sum(v > 0 for v in d), sum(v < 0 for v in d),
            d.count(0), sum(v > 1 for v in d), sum(v < -1 for v in d))


def audit(pairs):
    n = 2 * len(pairs)
    totals = []
    for switches in product((0, 1), repeat=len(pairs)):
        d = [pair[j ^ swap][3] - row[2] for pair, swap in zip(pairs, switches)
             for j, row in enumerate(pair)]
        totals.append(metrics(d))
    assert len(totals) == 2 ** len(pairs)
    lo = tuple(map(min, zip(*totals)))
    hi = tuple(map(max, zip(*totals)))

    # Independent bounds. Sum each preparation's extrema separately.
    local = []
    for pair in pairs:
        x, y = sorted(r[2] for r in pair)
        u, v = sorted(r[3] for r in pair)
        ordered, reversed_order = metrics([u - x, v - y]), metrics([v - x, u - y])
        local.append((ordered, reversed_order))
    assert lo[1] == sum(a[1] for a, _ in local)
    assert hi[1] == sum(b[1] for _, b in local)
    rows = [row for pair in pairs for row in pair]
    assert lo[0] == hi[0] == sum(r[3] for r in rows) - sum(r[2] for r in rows)
    for j in range(len(lo)):
        assert lo[j] == sum(min(a[j], b[j]) for a, b in local)
        assert hi[j] == sum(max(a[j], b[j]) for a, b in local)
    print("cores", n, "assignments", len(totals))
    print("metric retained minimum maximum")
    labels = ("mean", "mean_absolute", "positive", "negative", "zero", "strict_pos", "strict_neg")
    for j, label in enumerate(labels):
        denominator = n * 10000 if j < 2 else 1
        print(label, *(Fraction(item[j], denominator) for item in (totals[0], lo, hi)))


if __name__ == "__main__":
    print("difference units 0.0001, means in reflectance units")
    groups = read()
    audit(groups)
    remaining = [p for p in groups if all(row[0] != 8 for row in p)]
    assert len(remaining) == 5
    audit(remaining)
