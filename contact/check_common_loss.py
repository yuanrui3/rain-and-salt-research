"""Audit the common-loss report by direct simulation and finite differences."""
from fractions import Fraction as Q
from math import dist, sqrt
from pathlib import Path

import numpy as np

from compare import f

HERE = Path(__file__).resolve().parent


def audit(rows):
    def one(*key):
        values, = [line[len(key):] for line in rows if line[:len(key)] == list(key)]
        return values

    assert len(rows) == 40+1+16+6
    start = np.array([f.replay(False, branch, 8, 1)[0] for branch in (False, True)])
    upper = f.Y >= 0
    left = upper & (f.X <= 0)
    right = upper & ~left
    hit = start[0] != start[1]
    totals = one("totals")
    assert list(map(int, totals[3:])) == [int(np.sum(hit & g)) for g in (left, right)]
    xyz = []
    for j in range(17):
        loss = j*left/512 + (16-j)*right*9/4096
        depths = start-loss
        assert np.all(depths >= 0)
        assert np.array_equal(depths > 0, start > 0)
        assert np.array_equal(depths[1]-depths[0], start[1]-start[0])
        assert [Q(z.sum()) for z in depths] == list(map(Q, totals[:2]))
        material = [f.evaluate(f.UV, z, 100, z > 0, mode="reference") for z in depths]
        xyz.append(material[1]-material[0])
        if j:
            delta = xyz[-2][left & hit, 3]-xyz[-1][left & hit, 3]
            minimum, unresolved = one("step", str(j))
            assert min(delta) > 0 and abs(float(minimum)-min(delta)) <= 1e-12
            assert int(unresolved) == int(sum(delta <= 1e-12))

    for ch, sl in (("rough", slice(3, 4)), ("normal", slice(3))):
        rms = dist(xyz[0][:, sl].ravel(), xyz[-1][:, sl].ravel())/sqrt(221)
        for name, value in (("analytic", rms), ("linear", 0.), ("repeat", 0.)):
            gap, half, decision = one("gap", name, ch)
            assert abs(float(gap)-value) <= 1e-12 and abs(float(half)-value/2) <= 1e-12
            assert int(decision) == int(value > 1e-12)

    # Test the original regions with null directions from measurement rows.
    records = [s.split() for s in (HERE/"zones.txt").read_text().splitlines()]
    for r in records:
        if r[0] != "box":
            continue
        def pair(s):
            return tuple(map(int, s.split(",")))
        loss = np.where(f.X <= 0, *pair(r[1]))
        wet = start*256 > loss
        both = wet.all(axis=0) & hit
        single = wet[0] ^ wet[1]
        fixed = [(int(not pair(r[2])[0]), 0), (0, int(not pair(r[2])[1]))]
        off, on = map(pair, r[-2:])
        probes = [(int(on[0] > 0), 0), (0, int(on[1] > 0))]
        methods = dict(masks=[], stamp_sum=[on], both_sums=[off, on],
                       one_depth=probes[1:], two_depths=probes)
        for name, measured in methods.items():
            rows_a = fixed+measured
            candidates = [(1, 0), (0, 1)]+[(-v, u) for u, v in rows_a]
            answers = [True]*3
            for a, b in candidates:
                if any(a*u+b*v for u, v in rows_a):
                    continue
                move = np.where(f.X <= 0, a, b)
                d = not move[single].any()
                surface = d and not move[both].any()
                answers = [old and new for old, new in zip(
                    answers, (d, surface, not d or surface), strict=True)]
            assert list(map(int, one("original", r[1], name))) == list(map(int, answers))


if __name__ == "__main__":
    audit([line.split() for line in (HERE/"common_loss.txt").read_text().splitlines()])
    print("Direct event replay, incremental decreases, endpoint gaps and 40 null checks passed")
