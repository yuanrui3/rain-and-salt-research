"""Replay the appearance report with dense table features and direct model layers."""
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
from compare import f, trial
from reference import POINTS, surface, PHASE, WAVES

HERE = Path(__file__).resolve().parent


def replay(loss, table):
    # Reconstruct the four-second drying scenario from geometry alone.
    x, y = np.asarray(POINTS).T
    hit = 4*x*x + 9*y*y <= 144
    before = .25*(y >= 0)
    dose = np.stack((before, before+.5*hit)) * np.where(x <= 0, .5, 1.)
    u, v = loss
    z = np.maximum(0., dose-np.where(x <= 0, u, v)/256)
    xy = np.column_stack(((x+8.5)/17, (y+6.5)/13))
    phase = 2*np.pi * xy @ np.array(WAVES)[:, :2].T + PHASE
    waves = np.tile(np.column_stack((np.sin(phase), np.cos(phase))), (2, 1))
    film = z.ravel()
    features = np.column_stack((waves, 2*film-1))
    neural = features
    for index in ("1", "2", "3"):
        neural = np.einsum("ni,ij->nj", neural, f.NET["w"+index])+f.NET["b"+index]
        if index != "3":
            neural = np.tanh(neural)
    direction, weights = table
    dense = trial.basis(features, direction) @ weights

    def convert(signal):
        a, b, c = (np.clip(signal, -1.5, 1.5).T * film)
        n = np.column_stack((.14*a, .14*b, np.ones_like(a)))
        n /= np.sqrt(np.sum(n*n, axis=1))[:, None]
        r = np.clip(.09+.42*film+.16*c, .04, 1)
        off, on = np.column_stack((n, r)).reshape(2, 221, 4)
        return on-off

    target = np.array([np.subtract(surface(i, j, b), surface(i, j, a))
                       for (i, j), a, b in zip(POINTS, *z, strict=True)])
    return dict(target=target, neural=convert(neural), table=convert(dense),
                base=convert(np.zeros_like(neural)), zero=np.zeros_like(target))


def expected(left, right, channel, method):
    cols = slice(3, 4) if channel == "rough" else slice(0, 3)
    a, b = (row["target"][:, cols] for row in (left, right))
    x, y = (row[method][:, cols] for row in (left, right))
    common = .5*(x+y)
    def norm(arr):
        return np.linalg.norm(arr.ravel()) / np.sqrt(221)
    def pooled(first, second):
        return np.hypot(norm(first-a), norm(second-b))/np.sqrt(2)
    return (norm(a-b)/2, pooled(x, y), norm(common-.5*(a+b)),
            norm((x-a)-(y-b))/2, pooled(common, common))


def check(lines):
    report = iter(line.split() for line in lines)
    table = trial.fit(*trial.training())
    scenarios = [(("control", "dry"), (96, 192), (97, 193)),
                 (("control", "near"), (96, 192-2**-10), (96, 192-2**-11))]
    for line in (HERE / "zones.txt").read_text().splitlines():
        row = line.split()
        if row[:1] == ["pair"]:
            scenarios.append((tuple(row[:3]), *(tuple(float(Fraction(x)) for x in s.split(","))
                                                  for s in row[3:5])))
    counts, seen = Counter(), set()
    channels = ("rough", "normal")
    methods = ("neural", "table", "base", "zero")
    for label, a, b in scenarios:
        left, right = replay(a, table), replay(b, table)
        for ch in channels:
            for method in methods:
                row = next(report)
                n = len(label)+2
                assert tuple(row[:n]) == label+(ch, method)
                values = expected(left, right, ch, method)
                np.testing.assert_allclose(list(map(float, row[n:n+5])), values, atol=1e-12, rtol=0)
                if label[0] == "control":
                    assert len(row) == n+5
                    continue
                h, e, _, _, collapsed = values
                decisions = []
                for test, comparator in (("bound", h), ("collapse", collapsed)):
                    d = comparator-e
                    flag = "win" if d > 1e-12 else ("loss" if d < -1e-12 else "tie")
                    decisions.append(flag)
                    if (a, b) not in seen:
                        counts[ch, method, test, flag] += 1
                        counts[ch, method, test, "resolved"] += int(h > 1e-12)
                assert row[n+5:] == decisions
        if label[0] == "pair":
            seen.add((a, b))
    assert len(seen) == 8 and len(scenarios) == 12
    for ch in channels:
        for method in methods:
            for test in ("bound", "collapse"):
                flags = ("win", "tie", "loss", "resolved")
                assert next(report) == ["distinct", ch, method, test,
                                        *(str(counts[ch, method, test, flag]) for flag in flags)]
    assert next(report, None) is None


if __name__ == "__main__":
    check((HERE / "appearance.txt").read_text().splitlines())
    print("Dense table and direct neural replay match all 96 rows and 16 counts")
