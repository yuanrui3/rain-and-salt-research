"""Check exact observation equivalence separately from surface changes."""
from fractions import Fraction as Q
from math import fsum, sqrt
from pathlib import Path

import numpy as np
import compare
import reference as ref
from shared_depth import identified
from zone_check import observe, sensor_indices

HERE = Path(__file__).resolve().parent
POINTS = ref.POINTS
EPS = 1e-12


def patterns(films, groups):
    off, on = films
    return [(sum((off[i] > 0) != (on[i] > 0) for i in g),
             sum(on[i] != off[i] and min(on[i], off[i]) > 0 for i in g))
            for g in groups]


def original():
    data = [s.split() for s in (HERE/"zones.txt").read_text().splitlines()]
    groups = [[i for i, (x, y) in enumerate(POINTS) if (x > 0) == side]
              for side in (False, True)]
    probes = sensor_indices()
    def split(s):
        return tuple(map(int, s.split(",")))
    checked = 0
    for r in data:
        if r[0] != "box":
            continue
        location = split(r[1])
        films, _, readings, _ = observe(location, probes)
        zones = patterns(films, groups)
        assert tuple(z[0] for z in zones) == split(r[5])
        off, on = [tuple(sum(f[i] > 0 for i in g) for g in groups) for f in films]
        assert (off, on) == (split(r[6]), split(r[7]))
        # Treat fixed coordinates as observed exactly.
        fixed = [row for length, row in zip(split(r[2]), [(1, 0), (0, 1)], strict=True)
                 if not length]
        sensor = [tuple(int(i in g and films[1][i] > 0) for g in groups) for i in probes]
        choices = dict(masks=[], stamp_sum=[on], both_sums=[off, on],
                       one_depth=sensor[:1], two_depths=sensor[1:])
        assert choices.keys() == readings.keys()
        for name, rows in choices.items():
            result = identified(fixed+rows, zones)
            previous, = [line for line in data if line[:3] == ["cell", name, r[1]]]
            assert result[0] == (Q(previous[4]) == 0)
            print("original", r[1], name, *map(int, result))
            checked += 1
    assert checked == 40


def history(j):
    t = Q(j, 16)
    u, v = 8*t, 9-9*t
    def depth(x, y, branch):
        start = int(256*ref.thickness(x, y, 8, branch))
        return max(Q(0), start - (Q(0) if y < 0 else (v if x > 0 else u)))/256
    films = [[depth(x, y, branch) for x, y in POINTS] for branch in (False, True)]
    observations = (tuple(tuple(z > 0 for z in f) for f in films),
                    tuple(map(sum, films)),
                    tuple(a-b for a, b in zip(films[1], films[0], strict=True)))
    return films, observations


def gap(a, b):
    diff = a-b
    result = sqrt(fsum(float(value)**2 for value in diff.ravel())/221)
    compare.close(result, np.linalg.norm(diff)/sqrt(221))
    return result


def run():
    original()
    ref_films, expected = history(0)
    x, y = compare.f.X, compare.f.Y
    upper = y >= 0
    groups = [np.flatnonzero(upper & (x <= 0)).tolist(),
              np.flatnonzero(upper & (x > 0)).tolist()]
    totals = tuple(map(len, groups))
    assert totals == (63, 56)
    zones = patterns(ref_films, groups)
    assert identified([totals, totals], zones) == (True, False, False)
    for sensor in ((1, 0), (0, 1)):
        assert identified([totals, totals, sensor], zones) == (True, True, True)
    print("totals", *expected[1], "active_sites", *(both for single, both in zones))
    contact = upper & (4*x*x + 9*y*y <= 144)
    left = contact & (x <= 0)
    start, _ = compare.matched(8)
    signed, control = [], []
    for j in range(17):
        films, observations = history(j)
        assert observations == expected
        z = np.array(films, dtype=float)
        losses = np.where(x <= 0, j/2, 9*(16-j)/16)
        compare.close(z, np.maximum(0, start-upper*losses/256))
        assert (z[:, upper] > 0).all()
        target = np.array([[ref.surface(a, b, amount)
                            for (a, b), amount in zip(POINTS, row, strict=True)] for row in z])
        compare.close(target, compare.render(z, "reference", None))
        signed.append(target[1]-target[0])
        base = compare.render(z, "base", None)
        control.append(base[1]-base[0])
        compare.close(control[-1], control[0])
        compare.close(signed[-1][~contact], signed[0][~contact])
    changes = -np.diff(np.stack(signed)[:, left, 3], axis=0)
    assert changes.shape == (16, zones[0][1])
    for j, row in enumerate(changes, 1):
        print("step", j, f"{min(row):.14e}", int((row <= EPS).sum()))
    assert np.all(changes > 0)
    for name, a, b in (("analytic", signed[0], signed[-1]),
                       ("linear", control[0], control[-1]),
                       ("repeat", signed[0], signed[0])):
        for field, cols in (("rough", slice(3, 4)), ("normal", slice(0, 3))):
            rms = gap(a[:, cols], b[:, cols])
            if name != "analytic":
                assert rms <= EPS
            print("gap", name, field, f"{rms:.14e}", f"{rms/2:.14e}", int(rms > EPS))


if __name__ == "__main__":
    run()
