"""Report separate per-site distances and group thresholds for ReadoutPlan.md."""
from pathlib import Path
import sys
import numpy as np
from readout import compare, TOL


def summary(rows):
    m, u, zero, middle, full = rows.T
    assert np.all(abs(zero-u) <= TOL)
    delta = full-middle
    return (int(np.sum(middle > u+TOL)), int(np.sum(u < m-TOL)),
            int(np.sum((u < m-TOL) & (abs(middle-m) <= TOL))),
            int(np.sum(delta > TOL)), int(np.sum(abs(delta) <= TOL)),
            int(np.sum(delta < -TOL)))


def numbers(row):
    return ' '.join(f'{value:.11e}' for value in row)


def report(groups):
    for shift, channel, rows in groups:
        assert rows.shape == (16, 5)
        print('second_u_offset', shift, channel)
        print('u v M U J0 Jhalf J1')
        for i, row in enumerate(rows):
            print((i//4+.5)/4, (i%4+.5)/4, numbers(row))
        print('median half-distances', numbers(np.median(rows/2, axis=0)))
        print('half_helps uncertainty_cost half_recovers full_beats ties loses')
        print(*summary(rows))


def frozen():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from materials.ice import evaluate, load_model
    model = load_model()

    def response(mode):
        return lambda uv, x: evaluate(uv, x, 0, 1, model, mode)

    return {name:response(name) for name in ('base', 'reference', 'neural')}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(compare(frozen()))
