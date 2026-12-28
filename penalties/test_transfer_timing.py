"""Invert each changed minute and scalar lamp to find eligible packet starts."""
from collections import defaultdict
from pathlib import Path
import numpy as np
from test_transfer_light import LAMPS, point, unit
from transfer_timing import packets, groups

HERE = Path(__file__).resolve().parent


def inverse(q):
    gaps = np.zeros((3, 152))
    for t, i in zip(*np.nonzero((q[0] != q[1]).any(axis=-1)), strict=True):
        for j, (theta, phi) in enumerate(LAMPS):
            a, b = [point(unit([int(2*x-255) for x in color[:3]]), color[3]/255, theta, phi)
                    for color in q[:, t, i]]
            for k, start in enumerate([t-16, t-j, t+j-32]):
                if 0 <= start < 152:
                    gaps[k, start] = max(gaps[k, start], abs(a-b))
    return gaps


def main():
    records = defaultdict(list)
    for m, _, item in groups():
        if item:
            _, q = item
            expected = inverse(q)
            actual = packets(q)
            np.testing.assert_allclose(expected, actual, atol=1e-9, rtol=0)
            assert np.array_equal(expected > 1e-10, actual > 1e-10)
            records[m].append(expected)
    txt = iter((HERE/'transfer-timing.txt').read_text().splitlines())
    counts = {s[0]: s[1:3] for s in map(str.split, (HERE/'transfer-light.txt').read_text().splitlines())
              if s[0] in records}
    for mode, rows in records.items():
        assert next(txt).split() == [mode, *counts[mode], str(len(rows)*152)]
        assert len(rows) == int(counts[mode][1])
        active = [{(i, s) for i, row in enumerate(rows) for s in range(152) if row[k, s] > 1e-10}
                  for k in range(3)]
        for k, name in enumerate(('simultaneous', 'forward', 'reverse')):
            row = next(txt).split()
            selected = active[k]
            per_start = [sum(s == t for _, s in selected) for t in range(152)]
            assert row[0] == name
            assert list(map(int, row[1:3])) == [len(selected), len({i for i, _ in selected})]
            assert abs(float(row[3])-max(v[k].max() for v in rows)) < 1e-9
            assert list(map(int, row[4:])) == [len(selected-active[0]), len(active[0]-selected),
                                               min(per_start), max(per_start)]
        assert active[1] == active[2]
        tally = [0, 0, 0]
        for v in rows:
            for f, r in zip(v[1], v[2], strict=True):
                tally[0 if f > r+1e-10 else 1 if r > f+1e-10 else 2] += 1
        assert next(txt).split() == ['forward_minus_reverse', *map(str, tally)]
    assert next(txt, None) is None
    # Boundary events can enter a sweep but never a simultaneous centre.
    for t in (0, 183):
        q = np.tile([128, 128, 255, 25], (2, 184, 16, 1))
        q[1, t, 0, 3] += 1
        v = packets(q)
        assert not v[0].any()
        np.testing.assert_allclose(v, inverse(q), atol=1e-9, rtol=0)
        assert v[1, min(t, 151)] > 0 and v[2, min(t, 151)] > 0


if __name__ == '__main__':
    main()
