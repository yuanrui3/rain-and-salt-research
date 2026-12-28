"""Scalar weather and material oracle, then cover each sequence from its high end."""
from math import floor
from pathlib import Path
from statistics import median
import numpy as np
from test_patch_return import fixture, load_model, scalar, path, smooth, MODES
from test_patch_witness import bracket
from test_patch_memory import codes


def expanded(z, event):
    n, lo, hi, _ = bracket(z)
    if n == 1:
        return np.array([z[1]]), np.array([z[1]])
    raw = np.arange(65536)/65535
    grid = np.union1d(raw[(raw >= lo) & (raw <= hi)], [z[1]])
    assert len(grid) == n
    # Use zero and unit rime as anchors, independently of the endpoints.
    edges = {lo, hi}
    for a, b in zip(path((z[0], 0.), event, False), path((z[0], 1.), event, False), strict=True):
        assert a[0] == b[0] < 0
        scale = 216.75*smooth(-a[0]/1.6)
        for j in range(217):
            x = ((j+.5)/scale-a[1])/(b[1]-a[1])
            if lo < x < hi:
                edges.add(x)
    edges = sorted(edges)
    inside = [(a+b)/2 for a, b in zip(edges, edges[1:])]
    return grid, np.union1d(grid, inside)


def forecast(z, event, grid, base):
    if len(grid) == 1:
        return np.zeros((1, 1), dtype=int)
    assert all(codes((z[0], r))[:2] == codes(z)[:2] for r in (grid[0], grid[-1]))
    # An increase in the sum detects any byte change under coordinatewise monotonicity.
    result = np.zeros(len(grid), dtype=np.int64)
    changes = []
    for a, b in zip(path((z[0], 0.), event, False), path((z[0], 1.), event, False), strict=True):
        u = smooth((floor(.5+255*smooth(-a[0]/1.25))/255-.04)/.9)
        by_code = np.floor(.5+255*(.09+u*base)).astype(np.int16)
        assert (np.diff(by_code, axis=0) >= 0).all()
        rr = a[1]+(b[1]-a[1])*grid
        f = np.floor(.5+216.75*rr*smooth(-a[0]/1.6)).astype(int)
        assert (np.diff(f) >= 0).all()
        changes.append((by_code, f))
        result += by_code.sum(axis=1)[f]
    starts = np.r_[0, 1+np.flatnonzero(np.diff(result))]
    return np.concatenate([table[f[starts]] for table, f in changes], axis=1)


def reverse(y, physical):
    i = len(y)-1
    groups = 0
    while i >= 0:
        for cap in ((1, 1) if physical else (2,)):
            end = i
            while i and int((y[end]-y[i-1]).max()) <= cap:
                i -= 1
        groups += 1
        i -= 1
    return groups


def verify():
    here = Path(__file__).resolve().parent
    model = load_model()
    starts, _, events = fixture(model)
    base = np.concatenate([scalar(model, mode, 100) for mode in MODES], axis=1)
    rows = np.loadtxt(here/'patch-fill.txt', skiprows=1, dtype=int)
    assert rows.shape == (26, 9)
    for i, (z, event) in enumerate(zip(starts, events['cold'], strict=True)):
        assert rows[i, 0] == i
        for j, grid in enumerate(expanded(z, event)):
            assert len(grid) == rows[i, 1+j]
            y = forecast(z, event, grid, base)
            assert [len(y), reverse(y, False), reverse(y, True)] == list(rows[i, 3+j::2])
            del y
    for name, col, tolerance in [('bits', 3, 0), ('bits', 5, 1), ('restart', 7, 1)]:
        archive = np.loadtxt(here/f'patch-{name}.txt')
        data = rows[:, col].tolist()
        assert list(archive[tolerance, :5]) == [tolerance, min(data), median(data),
                                               max(data), (max(data)-1).bit_length()]
    assert (rows[:, 3] < rows[:, 4]).sum() == 21
    assert np.array_equal(rows[:, 5::2], rows[:, 6::2])
    assert [i for i, row in enumerate(rows.tolist())
            if (row[3]-1).bit_length() < (row[4]-1).bit_length()] == [1, 20]
    assert rows[:, 4].max() == 7547


if __name__ == '__main__':
    verify()
