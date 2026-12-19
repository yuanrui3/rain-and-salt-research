"""Inspect calibration and evaluation assignments without fitting or reading nights."""
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'chronology'))
from predict import audit, study
import train
import check as material_check

table = study.base.trial
surface = table.pairs


def require(condition, field):
    if not condition:
        raise ValueError(field)


def calibration(module, prepare):
    calls = []
    features = module._features

    class BeforeTargets(Exception):
        pass

    def record(uv, frost, seed):
        calls.append((seed, uv.copy(), frost.copy()))
        return features(uv, frost, seed)

    def stop(x):
        require(x.shape == (24576, 9), 'calibration size')
        raise BeforeTargets(x.copy())

    with patch.object(module, '_features', record), patch.object(module, '_target', stop):
        try:
            prepare()
        except BeforeTargets as event:
            return calls, event.args[0]
    raise AssertionError('Target boundary not reached')


def inspect_calibration():
    net, x = calibration(train, train.fit)
    tab, y = calibration(table, table.training)
    np.testing.assert_array_equal(x, y)
    design = [(s, f) for s in range(16) for f in (.1, .25, .4, .6, .8, 1.)]
    for a, b, (seed, level) in zip(net, tab, design, strict=True):
        require(a[0] == b[0] == seed, 'calibration phase')
        require(a[1].shape == (256, 2) and a[2].shape == (256,), 'calibration input')
        np.testing.assert_array_equal(a[1], b[1])
        np.testing.assert_array_equal(a[2], b[2])
        require(np.all(a[2] == level), 'calibration level')
    seeds = {call[0] for call in net}
    require(set(material_check.SEEDS) == set(range(100, 104)), 'check seeds')
    require(seeds.isdisjoint(material_check.SEEDS), 'calibration overlap')
    print('calibration matching_rows', len(x), 'seeds', len(seeds), 'overlap', 0)


def trace(run, module, function):
    # Encode the branch index as an exactly representable tag. The stub returns
    # it in the fourth channel, so we can verify the scatter as well as the gather.
    tags = np.arange(2048).reshape(512, 2, 2)/2048.
    seeds = np.full(tags.size, -1, int)
    points = np.empty((tags.size, 64, 2))
    visits = np.zeros(tags.size, int)

    def record(uv, values, seed, mask, *unused):
        values = values.reshape(-1, 64)
        require(np.all(values == values[:, :1]), 'branch tags')
        ids = (values[:, 0]*2048).astype(int)
        require(np.all(ids/2048. == values[:, 0]) and np.all((ids >= 0) & (ids < 2048)), 'tag range')
        require(np.all(np.asarray(mask) == 1), 'support')
        np.add.at(visits, ids, 1)
        seeds[ids] = seed
        points[ids] = uv.reshape(-1, 64, 2)
        out = np.tile([0., 0., 1., .125], (values.size, 1))
        out[:, 3] += .5*values.ravel()
        return out

    with patch.object(module, function, record):
        result = run(tags).reshape(2048, 64, 4)
    require(np.all(visits == 1), 'branch coverage')
    require(np.all(result[..., 3] == .125 + .5*tags.reshape(-1, 1)), 'scatter')
    return seeds, points


def validate(seeds, points, grids):
    expected = np.repeat(np.tile(np.arange(4), 128), 4)
    require(np.array_equal(seeds, 100+expected), 'phase')
    require(np.array_equal(points, grids[expected]), 'coordinates')


def reject_swap(original, grids, field):
    seeds, points = (v.copy() for v in original)
    selected = seeds if field == 'phase' else points
    selected[:8] = selected[np.r_[4:8, 0:4]]
    try:
        validate(seeds, points, grids)
    except ValueError as error:
        if str(error) != field:
            raise
    else:
        raise AssertionError('Accepted balanced swap')


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    inspect_calibration()
    np.testing.assert_array_equal(study.IDS, np.arange(512))
    np.testing.assert_array_equal(study.FOLD, np.tile(np.repeat(range(4), 4), 32))
    grids = np.asarray(surface.coordinates())
    require(grids.shape == (4, 64, 2), 'grid shape')
    require(len(np.unique(grids.reshape(-1, 2), axis=0)) == 256, 'distinct sites')
    counts = np.zeros((4, 4), int)
    np.add.at(counts, (study.FOLD, study.IDS % 4), 1)
    require(np.all(counts == 32) and np.all(counts.sum(0)-counts == 96), 'fold balance')
    for f, row in enumerate(counts):
        print('fold', f, 'excluded', *row, 'training', *(counts.sum(0)-row))

    paths = [
        ('neural', lambda x: study.material(x, 'neural'), surface, 'evaluate'),
        ('reference', lambda x: study.material(x, 'reference'), surface, 'evaluate'),
        ('lookup', lambda x: table.table_surface(x, study.IDS, None), table, 'lookup'),
        ('audit', lambda x: audit.render(x.reshape(-1, 2), 'neural'), audit, 'evaluate')]
    for name, func, module, attribute in paths:
        with patch.object(audit, 'load_model', return_value=None):
            assignment = trace(func, module, attribute)
        validate(*assignment, grids)
        for field in ('phase', 'coordinates'):
            reject_swap(assignment, grids, field)
        print('path', name, 'branches', len(assignment[0]), 'sites_per_branch', grids.shape[1])
    seeds, points = assignment
    grid_id = {grid.tobytes(): j for j, grid in enumerate(grids)}
    by_grid = np.zeros((4, 4), int)
    for seed, uv in zip(seeds[::4], points[::4], strict=True):
        by_grid[grid_id[uv.tobytes()], seed-100] += 1
    require(np.array_equal(by_grid, 128*np.eye(4)), 'grid counts')
    for j, row in enumerate(by_grid):
        print('coordinates', j, 'nights', *row)
    print('PASS calibration design, fold balance, four paths and eight rejected swaps')


if __name__ == '__main__':
    run()
