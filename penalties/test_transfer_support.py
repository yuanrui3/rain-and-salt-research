"""Recover hit counts from minute indices and check the scalar angular support."""
from pathlib import Path
from collections import defaultdict
import numpy as np
from test_transfer_timing import inverse
from test_transfer_light import point, unit, LAMPS
from transfer_support import diagnose, groups


def main():
    here = Path(__file__).resolve().parent
    rows = iter((here/'transfer-support.txt').read_text().splitlines())
    support = defaultdict(list)
    for m, _, item in groups():
        if item is None:
            continue
        key, q = item
        line = next(rows).split()
        assert line[:4] == [m, *map(str, key)]
        minute = int(line[4])
        t, site = np.nonzero((q[0] != q[1]).any(axis=2))
        assert set(t) == {minute-1}
        for theta, phi in LAMPS:
            diff = []
            for j in site:
                a, b = [point(unit([int(2*v-255) for v in color[:3]]), color[3]/255, theta, phi)
                        for color in q[:, minute-1, j]]
                diff.append(abs(a-b))
            assert max(diff) > 1e-10
        hit = [s for s in range(1, 153) if s <= minute <= s+32]
        same = [minute-16] if 17 <= minute <= 168 else []
        assert list(map(int, line[5:])) == [33, 1, len(hit), len(same), 0, 0, 0]
        for row, desired in zip(inverse(q), [same, hit, hit], strict=True):
            assert list(1+np.flatnonzero(row > 1e-10)) == desired
        support[m].append(set(hit))
    for mode, sets in support.items():
        all_hit = sorted(set.intersection(*sets))
        assert all_hit
        assert next(rows).split() == ['peak', mode, str(len(sets)), *map(str, all_hit)]
    assert next(rows, None) is None
    # The single-minute rule must decline nulls and multiple changed minutes.
    toy = np.tile([128, 128, 255, 25], (2, 184, 16, 1))
    assert not diagnose(toy)[2]
    toy[1, [5, 12], 0, 3] += 1
    assert not diagnose(toy)[2]


if __name__ == '__main__':
    main()
