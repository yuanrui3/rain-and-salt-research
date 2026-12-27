"""Oblique two-site identity controls. See ObliquePlan.md."""
from math import pi, sqrt
import numpy as np
from geometry import close, distances, reduce_sites

keys = [(r, i, j) for r in range(164) for i in (0, 2) for j in range(16)]
a, b = (30, 0), (81, 15)


def assemble(records):
    remaining = set(keys)
    out = np.empty((164, 4, 16, 3))
    for key, pair in records:
        if key not in remaining:
            raise ValueError('duplicate or unknown')
        remaining.remove(key)
        r, i, j = key
        out[r, i:i+2, j] = pair
    if remaining:
        raise ValueError('missing')
    return out


def fixture():
    field = np.zeros((164, 4, 16, 3))
    field[..., 2] = 1
    for (r, j), s in [(a, 1), (b, -1)]:
        for i, m, d in [(0, (0, 0, 1), (1, 0, 0)),
                        (2, (.8, 0, .6), (.3*s, sqrt(3)/2, -.4*s))]:
            for k in (0, 1):
                field[r, i+k, j] = sqrt(3)/2*np.array(m)+(.5-k)*np.array(d)
    records = [(key, field[r, i:i+2, j]) for key in keys for r, i, j in [key]]
    assert np.array_equal(assemble(reversed(records)), field)
    for invalid in (records[:-1], records + records[:1]):
        try:
            assemble(invalid)
        except ValueError:
            continue
        raise AssertionError('invalid keys accepted')
    return field


def swap(field, exchanges):
    out = field.copy()
    for (r, j), (t, k) in exchanges:
        out[r, 2:, j] = field[t, 2:, k]
        out[t, 2:, k] = field[r, 2:, j]
    return assemble([((r, i, j), out[r, i:i+2, j]) for r, i, j in keys])


def test():
    field = fixture()
    moved = swap(field, [(a, b)])
    split = swap(field, [(a, (30, 1)), (b, (81, 14))])
    unit = (pi/3)**2
    p = np.array([1.4, 1, unit, 1, 2.4])
    q = np.array([2.6, 3, 3*unit, 2.2, 4])
    single = np.array([1, 1, unit, 1, 4/3])
    for rotation in (False, True):
        base = distances(field, rotation)
        for sample, left, right, total, kept, count in [
                (field, p, q, p+q, q, 0),
                (moved, q, p, p+q, p, 2),
                (split, single, single, 4*single, 2*single, 4)]:
            d = distances(sample, rotation)
            close(d[a]**2, left)
            close(d[b]**2, right)
            close((d**2).sum(axis=(0, 1)), total)
            close(reduce_sites(d, False), np.sqrt(total/2624))
            close(reduce_sites(d, True), np.sqrt(kept/2608))
            assert np.any(abs(d-base) > 1e-12, axis=2).sum() == count
    print('PASS oblique transport, keyed order, missing and duplicate keys, two late pair swaps')


if __name__ == '__main__':
    test()
