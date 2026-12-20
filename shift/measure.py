"""Registration bounds for the original signed contact experiment."""
from itertools import product
from pathlib import Path
import sys
import numpy as np

from geometry import Bounds, GRID, MODES, preference
from direct import direct, verify

CONTACT = Path(__file__).resolve().parents[1]/'contact'
sys.path.insert(0, str(CONTACT))
import compare

TIMES = (2, 8, 12, 14, 16)
PAIRS = (('neural', 'omitted'), ('table', 'omitted'), ('neural', 'table'))
CHANNELS = (('rough', slice(3, 4)), ('normal', slice(0, 3)))
RADII = (0, GRID//4, GRID)


def originals(t, table):
    rows = (CONTACT/'results.txt').read_text(encoding='ascii').splitlines()
    states, target = compare.matched(t)
    assert target.shape == (2, 221, 4)
    expected = list(product(range(-8,9), range(-6,7)))
    np.testing.assert_array_equal(compare.f.XY, expected)
    output = {}
    for name in ('neural','table','omitted'):
        pred = compare.render(states, name, table)
        error = (pred[1]-pred[0])-(target[1]-target[0])
        mean = (np.mean(np.abs(error[:,3])), np.linalg.norm(error[:,:3], axis=1).mean())
        row, = [fields for fields in map(str.split, rows)
                if len(fields) == 10 and fields[:2] == [str(t), name]]
        np.testing.assert_allclose(mean, list(map(float, row[4:6])), rtol=0, atol=5.01e-10)
        output[name] = pred.reshape(2, 17, 13, 4)
    np.testing.assert_array_equal(output['omitted'][0], output['omitted'][1])
    if t == 12:
        assert np.all(target[0] == target[0, 0])
    output['target'] = target.reshape(2, 17, 13, 4)
    return output


def decisions(fields, t):
    model = Bounds(*fields)
    verify(fields, model)
    limits = [model.crossing(m) for m in MODES]
    if t == 12:
        assert limits[0] == limits[1]
    elif t in (2, 14, 16):
        assert limits == ['tie']*3
    cache = {}
    for mode, limit in zip(MODES, limits, strict=True):
        if ':' not in limit:
            continue
        left, right = map(int, limit.split(':'))
        assert 0 <= left < right <= GRID and left+1 == right
        for index in (left, right):
            if index not in cache:
                cache[index] = direct(*fields, index/GRID)
            observed = model.values(mode, index)
            np.testing.assert_allclose(observed, cache[index][mode], rtol=0, atol=1e-12)
            label = preference(*model.integers(mode, index))
            assert (label in ('first', 'second')) == (index == left)
    for index in RADII:
        if t == 12:
            assert model.integers('common', index) == model.integers('separate', index)
        if t in (2, 14, 16):
            assert all(model.integers(mode, index) == (0, 0) for mode in MODES)
    for mode, limit in zip(MODES, limits, strict=True):
        cells = []
        for radius in RADII:
            lo, hi = model.values(mode, radius)
            cells.extend((f'{lo:.12e}', f'{hi:.12e}', preference(*model.integers(mode, radius))))
        yield [mode, limit, *cells]


def report():
    table = compare.trial.fit(*compare.trial.training())
    lines = ['s channel first second mode strict_limit_over_1048576 '
             'low0 high0 sign0 low25 high25 sign25 low100 high100 sign100']
    for t in TIMES:
        data = originals(t, table)
        for channel, selection in CHANNELS:
            for one, two in PAIRS:
                fields = tuple(data[key][..., selection] for key in (one, two, 'target'))
                for row in decisions(fields, t):
                    lines.append(' '.join([str(t), channel, one, two, *row]))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report(), end='')
