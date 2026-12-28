"""Check when the window alone determines exposure, independent of lamp order."""
from collections import defaultdict
import numpy as np
from transfer_timing import packets, groups, EPS, light


def diagnose(q):
    times = 1+np.flatnonzero((q[0] != q[1]).any(axis=(1, 2)))
    raw = np.abs(np.diff(light(q), axis=0)[0])
    lamps = (raw[times-1].max(axis=1) > EPS).sum(axis=1)
    overhead = raw[:, :, 0].max(axis=1)
    repeated = np.array([max(overhead[s:s+33]) for s in range(152)]) > EPS
    centre = overhead[16:168] > EPS
    same, forward, reverse = packets(q) > EPS
    valid = len(times) == 1 and lamps[0] == 33
    if valid:
        minute = times[0]
        starts = np.arange(1, 153)
        assert np.array_equal(repeated, (starts <= minute) & (minute <= starts+32))
        assert np.array_equal(centre, starts+16 == minute)
        assert repeated.sum() == min(152, minute)-max(1, minute-32)+1
    return (times, lamps, valid, repeated, centre,
            (repeated != forward).sum(), (repeated != reverse).sum(), (centre != same).sum())


def main():
    cases = defaultdict(list)
    for mode, _, item in groups():
        if item is None:
            continue
        (family, x, y), q = item
        times, lamps, valid, repeated, centre, *diff = diagnose(q)
        print(mode, family, x, y, ','.join(map(str, times)), ','.join(map(str, lamps)),
              int(valid), repeated.sum(), centre.sum(), *diff)
        cases[mode].append(repeated)
    for mode, rows in cases.items():
        counts = np.sum(rows, axis=0)
        print('peak', mode, counts.max(), *list(1+np.flatnonzero(counts == counts.max())))


if __name__ == '__main__':
    main()
