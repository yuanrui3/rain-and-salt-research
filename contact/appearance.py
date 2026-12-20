"""Transfer previously selected physical witnesses into signed material fields."""
from collections import Counter
from fractions import Fraction as Q
from math import fsum, sqrt
from pathlib import Path

import numpy as np
import compare
import reference as ref
import zone_check
from paired_error import score, verdict

METHODS = ("neural", "table", "base", "zero")
CHANNELS = {"rough": slice(3, 4), "normal": slice(0, 3)}
HERE = Path(__file__).resolve().parent


def pairs():
    rows = []
    for line in (HERE / "zones.txt").read_text().splitlines():
        if line.startswith("pair "):
            _, obs, role, left, right, distance = line.split()
            key = tuple(tuple(map(Q, entry.split(","))) for entry in (left, right))
            assert all(len(entry) == 2 and all(0 <= a <= 96 for a in entry) for entry in key)
            rows.append((obs, role, key, Q(distance)))
    assert len(rows) == len(set(row[:2] for row in rows)) == 10
    assert len(set(row[2] for row in rows)) == 8
    return rows


def branches(obs, key, distance):
    first, second = [zone_check.observe(loss, zone_check.sensor_indices()) for loss in key]
    assert first[1] == second[1] and first[2][obs] == second[2][obs]
    if distance is not None:
        assert first[2]["two_depths"] != second[2]["two_depths"]
        total = sum((a-b)**2 for a, b in zip(first[3], second[3], strict=True))
        assert Q(total, 221 * 256**2) == distance > 0
    fields = np.array([first[0], second[0]], dtype=float) / 256
    assert fields.shape == (2, 2, 221)
    start, _ = compare.matched(8)
    for losses, films in zip(key, fields, strict=True):
        u, v = map(float, losses)
        change = np.where(compare.f.X <= 0, u, v)/256
        compare.close(films, np.maximum(start-change, 0))
    return fields


def effects(films, table):
    outside = np.array([not ref.inside(x, y) for x, y in ref.POINTS])
    result = {}
    for method in ("reference", *METHODS[:-1]):
        materials = compare.render(films, method, table)
        if method == "reference":
            scalar = [[ref.surface(x, y, z) for (x, y), z in zip(ref.POINTS, row, strict=True)]
                      for row in films]
            compare.close(materials, scalar)
        action = materials[1]-materials[0]
        compare.close(action[outside], 0)
        result[method] = action
    result["zero"] = np.zeros_like(result["reference"])
    return result


def direct(t, p):
    # Evaluate loss by summing components at one location at a time.
    a, b = t.reshape(2, -1).tolist()
    x, y = p.reshape(2, -1).tolist()
    mid = [(i+j)*.5 for i, j in zip(a, b, strict=True)]
    common = [(i+j)*.5 for i, j in zip(x, y, strict=True)]
    def ss(u, v):
        return fsum((i-j)**2 for i, j in zip(u, v, strict=True))
    def both(u, v):
        return sqrt((ss(u, a)+ss(v, b))/442)
    residual = [(i-j)-(k-l) for i, j, k, l in zip(x, a, y, b, strict=True)]
    return (both(mid, mid), both(x, y), sqrt(ss(mid, common)/221),
            sqrt(fsum(e*e for e in residual)/884), both(common, common))


def measure(fields, table):
    data = [effects(states, table) for states in fields]
    for channel, cols in CHANNELS.items():
        def get(method):
            return np.stack([row[method][:, cols] for row in data])
        t = get("reference")
        midpoint = np.stack([t.mean(0)]*2)
        h = score(t, midpoint).bound
        compare.close(score(t, midpoint), [h, h, 0, h, h])
        compare.close(score(t, t), [h, 0, 0, 0, h])
        for method in METHODS:
            p = get(method)
            r = score(t, p)
            compare.close(r, direct(t, p))
            compare.close(r, score(t[::-1], p[::-1]))
            compare.close([r.joint, r.collapsed],
                          np.hypot(r.bias, [r.difference, r.bound]))
            yield channel, method, r


def main():
    table = compare.trial.fit(*compare.trial.training())
    for role, key in (("dry", ((96, 192), (97, 193))),
                      ("near", ((96, 192-Q(1, 1024)), (96, 192-Q(1, 2048))))):
        for ch, method, r in measure(branches("masks", key, None), table):
            if role == "dry":
                assert not any(r)
            print("control", role, ch, method, *(f"{x:.13e}" for x in r))

    seen, counts = {}, Counter()
    for obs, role, key, gap in pairs():
        record = list(measure(branches(obs, key, gap), table))
        fresh = key not in seen
        assert seen.setdefault(key, record) == record
        for ch, method, r in record:
            primary, secondary = verdict(r.joint, r.bound), verdict(r.joint, r.collapsed)
            print("pair", obs, role, ch, method, *(f"{x:.13e}" for x in r), primary, secondary)
            if fresh:
                counts[ch, method, "bound", primary] += 1
                counts[ch, method, "collapse", secondary] += 1
                counts[ch, method, "resolved"] += int(r.bound > 1e-12)
    for ch in CHANNELS:
        for method in METHODS:
            for test in ("bound", "collapse"):
                nums = [counts[ch, method, test, v] for v in ("win", "tie", "loss")]
                assert sum(nums) == 8
                print("distinct", ch, method, test, *nums, counts[ch, method, "resolved"])


if __name__ == "__main__":
    main()
