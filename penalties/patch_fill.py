"""Insert rime examples between predicted frost crossings without moving the endpoints."""
import numpy as np
from patch_bits import fixture, family, states, study, load_model, trajectory
from patch_restart import reach


def crossings(z, event, grid):
    if len(grid) == 1:
        return grid
    pair = np.array([[z[0], grid[0]], [z[0], grid[-1]]])
    path = states(pair, np.tile(event, (2, 1)), 0)
    assert np.array_equal(path[:, 0, 0], path[:, 1, 0])
    depth = np.clip(-path[:, 0, 0]/1.6, 0, 1)
    a, b = (216.75*depth**2*(3-2*depth)*path[:, :, 1].T)
    assert (b > a).all()
    levels = np.arange(217)+.5
    t, j = np.where((a[:, None] < levels) & (levels < b[:, None]))
    w = (levels[j]-a[t])/(b[t]-a[t])
    boundaries = np.unique(np.r_[grid[0], grid[0]+w*(grid[-1]-grid[0]), grid[-1]])
    mid = (boundaries[1:]+boundaries[:-1])/2
    assert (boundaries[:-1] < mid).all() and (mid < boundaries[1:]).all()
    packed = study.SURFACE.packed(np.column_stack((np.full(len(mid), z[0]), mid)))
    assert (packed == study.SURFACE.packed(z)).all()
    # Check the forecast at the sampled interior points against the original evolution.
    for batch in np.array_split(mid, 1+len(mid)//256):
        starts = np.column_stack((np.full(len(batch), z[0]), batch))
        simulated = states(starts, np.tile(event, (len(batch), 1)), 0)
        actual = study.SURFACE.packed(simulated)[:, :, 2]
        weight = (batch-grid[0])/(grid[-1]-grid[0])
        predicted = np.floor(.5+a[:, None]+(b-a)[:, None]*weight)
        np.testing.assert_array_equal(actual, predicted)
    return np.union1d(grid, mid)


def count(y):
    exact = 1+sum(np.any(block[1:] != block[:-1], axis=1).sum()
                  for block in (y[i:i+257] for i in range(0, len(y), 256)))
    def groups(physical):
        i = total = 0
        while i < len(y):
            if physical:
                i = reach(y, reach(y, i, 1), 1)+1
            else:
                i = reach(y, i, 2)+1
            total += 1
        return total
    return int(exact), groups(False), groups(True)


def run():
    model = load_model()
    starts, _, events = fixture(model)
    print('id original filled exact exactF lookup lookupF restart restartF')
    for i, (z, event) in enumerate(zip(starts, events['cold'], strict=True)):
        grid = family(z)
        more = crossings(z, event, grid)
        rows, y = trajectory(z, event, more, model)
        pos = np.searchsorted(more, grid)
        assert np.array_equal(more[pos], grid)
        old = np.unique(np.searchsorted(rows, pos, side='right')-1)
        before, after = count(y[old]), count(y)
        assert before[0] <= after[0] and before[1] <= after[1]
        print(i, len(grid), len(more), *[v for pair in zip(before, after) for v in pair], flush=True)
        del y


if __name__ == '__main__':
    run()
