"""Registered directional contrasts. See LampPlan.md for the frozen comparisons."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import numpy as np

from lamp_decimal import interaction, projection, bisectors
from lamp_bounds import validate


def decision(x):
    return 'increase' if x > D('1e-10') else 'decrease' if x < -D('1e-10') else 'tie'


def nonnegative(value, key, log):
    if value < 0:
        if value < -D('1e-30'):
            raise ArithmeticError((key, value))
        log.append((key, value))
        return D(0)
    return value


def evaluate(field, method, key, log):
    assert field.ndim == 4 and field.shape[1:] == (4, 16, 3)
    assert field.dtype == np.float64 and np.isfinite(field).all()
    assert (field[..., 2] > 0).all()
    np.testing.assert_allclose(np.linalg.norm(field, axis=-1), 1, atol=1e-12, rtol=0)
    rows = []
    checked = 0
    raw_values = []
    for i, pair in enumerate(field):
        light, linear = D(0), D(0)
        for j in range(16):
            normals = pair[:, j]
            value, chord = interaction(normals, method, 52)
            raw_values.append(float(value))
            if method is projection and j in (0, 15):
                repeat, _ = interaction(normals, method, 72)
                assert abs(value-repeat) <= D('1e-25')
                nonnegative(repeat, (*key, i, j, 72), log)
                checked += 1
            light += nonnegative(value, (*key, i, j, 52), log)
            linear += chord
        rows.append((light/16, linear/16))
    assert checked == (2*len(field) if method is projection else 0)
    validate(field.transpose(0, 2, 1, 3), np.reshape(raw_values, (-1, 16)))
    return rows


def reduce_rows(rows, subset):
    keep = [row for i, row in enumerate(rows) if subset == 'all' or i != 30]
    clamped, chord = ((sum(col)/len(keep)).sqrt() for col in zip(*keep))
    return chord, chord/D(3).sqrt(), clamped


def original():
    values = {}
    for line in Path(__file__).with_name('results.txt').read_text().splitlines():
        f = line.split()
        if f[0] == 'direct' and f[3] in ('main', 'both'):
            values[tuple(f[1:4])] = D(f[4])
    assert len(values) == 8
    return values


def collect():
    from score import observations
    reference = original()
    scores, log = {}, []
    for arm, frost, first, second in observations():
        assert first.shape == second.shape == (164, 4, 16, 3)
        for tag, field, method in [('projection', first, projection),
                                   ('bisectors', second, bisectors)]:
            rows = evaluate(field, method, (tag, frost, arm), log)
            for group in ('all', 'omit30'):
                row = reduce_rows(rows, group)
                assert abs(row[0]-reference[group, frost, arm]) <= D('1e-12')
                scores[tag, group, frost, arm] = row
    assert len(scores) == 16
    return scores, log


def run():
    scores, log = collect()
    print('path subset frost arm chord linear clamped')
    for frost in ('byte', 'continuous'):
        for group in ('all', 'omit30'):
            paths = []
            for tag in ('projection', 'bisectors'):
                main, both = (scores[tag, group, frost, arm] for arm in ('main', 'both'))
                diff = tuple(y-x for x, y in zip(main, both))
                outcome = decision(diff[2])
                for arm, row in [('main', main), ('both', both), ('difference', diff)]:
                    suffix = [outcome] if arm == 'difference' else []
                    print(tag, group, frost, arm, *(f'{x:.12e}' for x in row), *suffix)
                paths.append((main+both, outcome))
            assert paths[0][1] == paths[1][1]
            assert all(abs(x-y) <= D('1e-11') for x, y in zip(paths[0][0], paths[1][0]))
    print('negative roundoff count', len(log))
    for key, value in log:
        print('roundoff', *key, value)
    print('PASS two input paths, original chords, 1312 precision repeats and four decisions')


if __name__ == '__main__':
    with localcontext() as ctx:
        ctx.prec = 52
        run()
