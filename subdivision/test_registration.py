"""Constructed controls for the released subdivision report."""
from contextlib import redirect_stdout
from io import StringIO
from math import dist, fsum, sqrt

import numpy as np
import compare as c

PERM = [1, 0, *range(2, 16)]
CHANNELS = {'normal': slice(3), 'roughness': slice(3, 4)}


def pulses():
    truth = np.zeros((1024, 16, 1))
    truth[0, 0] = truth[1, 1] = 1
    wrong = truth[:, PERM]
    np.testing.assert_array_equal(np.sort(truth, axis=1), np.sort(wrong, axis=1))
    for first, last, expected in [(truth, wrong, sqrt(8/8192)),
                                  (truth, wrong[:, PERM], 0.), (wrong, wrong, 0.)]:
        b, h, s, i, drift = c.components(np.stack([first, last]), truth)
        c.close(drift, expected)
        if first is wrong:
            assert h > 0 and i == 0
    print('Pulse drift', sqrt(8/8192), 'restored 0, common swap 0')


def individual(byte, gate, mode):
    # The evaluator is shared. Reconstruct coordinates without the batch grid.
    result = []
    for i in range(4):
        for j in range(4):
            uv = [[(2*i+1)/8, (2*j+1)/8]]
            result.append(c.surface.evaluate(uv, byte/255, 100, gate,
                                             c.surface.MODEL, mode)[0])
    return np.stack(result)


def registration():
    for mode in ('reference', 'neural'):
        cases = [(f, g) for f in (0, 31, 127, 217) for g in (0., .5, 1.)]
        frost, gate = np.array(cases).T
        batch = c.surface.material(frost/255, gate, mode)
        point = np.stack([individual(f, g, mode) for f, g in cases])
        assert np.max(abs(batch-point)) < 1e-12
        for label, cols in CHANNELS.items():
            delta = abs(batch[:, PERM, cols]-point[:, :, cols])
            changed = delta.max(axis=(1, 2)) > 1e-12
            active = frost*gate > 0
            assert not changed[~active].any()
            print(mode, label, 'detected', changed.sum(), 'of', active.sum(),
                  'active, ties', [key for key, tie in zip(cases, active & ~changed) if tie])
            assert changed[active].all()  # Regression check added after observing no ties.


def coverage():
    truth = np.zeros((1024, 2))
    truth[:3, 0] = -2.
    runs = np.stack([truth, truth])
    runs[1, :5] = [-2., 1.]
    stream = StringIO()
    with redirect_stdout(stream):
        c.endpoint('fixture', truth, truth, {'pulse': runs})
    lines = stream.getvalue().splitlines()
    assert lines[0] == 'fixture pairs 512 near-ties 511 shared 1 one 1 clear 510'
    assert lines[-1] == 'pulse 5 2'
    assert c.surface.packed(runs[1])[0, 2] == 217
    active = individual(217, 1., 'neural')
    base = [0., 0., 1., .09]
    for label, cols in CHANNELS.items():
        effect = fsum(dist(row[cols], base[cols]) for row in active)/16
        assert effect > 0
        for n, expected in [(1, 0.), (8, effect)]:
            row, = [r for r in lines if r.startswith(f'pulse {n} {label} ')]
            np.testing.assert_allclose([float(x) for x in row.split()[3:]],
                                       [expected/512, 0., expected], atol=5.01e-10, rtol=0)
            print(row)
    print('Changed and hidden', lines[-1])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    pulses()
    registration()
    coverage()
