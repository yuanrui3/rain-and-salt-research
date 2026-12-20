"""Reconstruct the mean contrast error at the published drift witnesses."""
from fractions import Fraction as F
from pathlib import Path

import numpy as np

import storm
from verify_joint import read
from verify_storm import parse

HERE = Path(__file__).resolve().parent


def groups(scores):
    def rms(method, lamp):
        return scores['packed', 'all', method, 'resolved', str(lamp)][0]

    result = {}
    for group, lamps in [('plane', range(1, 9)), ('outside', range(9, 13))]:
        change = {i: F(rms('both', i) - rms('main', i)) for i in lamps}
        assert all(abs(x) > F(1, 10**9) for x in change.values())
        result[group] = tuple(i for i, x in change.items() if x > 0)
        result[group + '_full'] = tuple(lamps)
    return result


def midpoint(signal, target):
    # Average schedules within each history before comparing histories.
    residual = (signal[:, :2] + signal[:, 2:]) / 2 - target
    return residual[:, 0] - residual[:, 1]


def verify(text):
    sets = read(text)
    scores = parse((HERE / 'storm.txt').read_text())
    ids = groups(scores)
    truth, inputs = storm.recovered()
    target = storm.illuminate(truth)[0]
    signals = [storm.illuminate(inputs[m][0])[0] for m in ('main', 'both')]
    means = [midpoint(s, target) for s in signals]
    # Rebuild the separate-lamp losses directly from the two schedule residuals.
    separate_errors = []
    for signal in signals:
        residual = signal.reshape(164, 2, 2, 16, 12) - target[:, None]
        separate_errors.append(np.mean((residual[:, :, 0] - residual[:, :, 1])**2,
                                       axis=(0, 1, 2)))
    rows = [s.split() for s in text.splitlines()[2:]]
    print('group witness midpoint timing total separate (1e-9 squared signal)')
    for name, (witnesses, _, _) in sets.items():
        header, = [r for r in rows if r[0] == name]
        assert tuple(map(int, header[1].split(','))) == ids[name]
        for mode, (gap, _, error, weights) in witnesses.items():
            record, = [r for r in rows if r[:3] == ['witness', name, mode]]
            mixed = np.zeros(12)
            mixed[np.array(ids[name]) - 1] = list(map(float, weights))
            for j, (arm, residual) in enumerate(zip(('main', 'both'), means, strict=True)):
                center = F(record[12+j]) - F(record[6+j])/4
                assert center >= 0
                measured = np.mean((residual @ mixed)**2)
                assert abs(measured - float(center)) < 1e-14
                # The separate-light score averages squares, not signals.
                separate = sum(w * F(scores['packed', 'all', arm, 'resolved', str(i)][0])**2
                               for i, w in zip(ids[name], weights, strict=True))
                assert abs(separate - F(record[14+j])) < F(1, 10**14)
                loss = sum(w * F(scores['packed', 'all', arm, 'resolved', str(i)][1])**2
                           for i, w in zip(ids[name], weights, strict=True))
                assert abs(separate_errors[j] @ mixed - float(loss)) < 1e-14
            parts = (error - gap/4, gap/4, error, (separate_errors[1] - separate_errors[0]) @ mixed)
            print(name, mode, *(f'{float(x*10**9):+.3f}' for x in parts))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    # Wet/dry, early/late. A constant offset cancels even at a biased midpoint.
    inputs = np.array([[9, 3, 7, 5], [4, 1, 9, 2]], dtype=float)
    truth = np.array([[4, 1], [8, 3]], dtype=float)
    np.testing.assert_array_equal(midpoint(inputs, truth), [1, 0])
    np.testing.assert_array_equal(midpoint(inputs[:, [2, 3, 0, 1]] + 3, truth), [1, 0])
    verify((HERE / 'joint.txt').read_text())
