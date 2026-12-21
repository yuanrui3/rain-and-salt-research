"""Score the two fixed edge assignments on the original contact replay."""
from pathlib import Path
import sys
import numpy as np
import edge_code as ec

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'contact'))
import compare as contact

METHODS = ('Zero', 'Limit', 'Direct', 'Cosine', 'Split', 'Height')
TOL = 1e-12


def slopes(normal):
    assert np.all(normal[:, 2] > 0)
    return -normal[:, :2]/normal[:, 2:3]


def assign(delta, incoming):
    site = delta.reshape(17, 13, 2)
    border = 0 if incoming else -1
    assert not site[border, :, 0].any() and not site[:, border, 1].any()
    use = slice(1, None) if incoming else slice(None, -1)
    return np.r_[site[use, :, 0].ravel(), site[:, use, 1].ravel()]


def rebuild(omission, edge, incoming):
    update = np.zeros((17, 13, 2))
    use = slice(1, None) if incoming else slice(None, -1)
    update[use, :, 0] = edge[:208].reshape(16, 13)
    update[:, use, 1] = edge[208:].reshape(17, 12)
    value = omission + update.reshape(221, 2)
    n = np.column_stack((-value, np.ones(221)))
    return n/np.linalg.norm(n, axis=1, keepdims=True)


def compare(a, b):
    if a > b+TOL:
        return 'higher'
    return 'lower' if a < b-TOL else 'tie'


def measure(normals, incoming):
    off, on = normals
    base = slopes(off)
    e = assign(slopes(on)-base, incoming)
    contact.close(rebuild(base, e, incoming), on)
    grad, cycle = ec.project(e)
    power = e @ e
    fraction = cycle @ cycle / power if power else None
    rows = {}
    for label in METHODS:
        size = 0
        if label == 'Limit':
            estimate = grad
        elif label == 'Zero':
            estimate = np.zeros_like(e)
        else:
            payload = ec.encode(label, e)
            size = len(payload)
            estimate = ec.decode(label, payload)
        restored = rebuild(base, estimate, incoming)
        loss = np.linalg.norm(e-estimate)/np.sqrt(412)
        vector_rms = np.linalg.norm(restored-on)/np.sqrt(221)
        rows[label] = (size, loss, vector_rms)
    return fraction, rows


def inputs():
    table = contact.trial.fit(*contact.trial.training())
    np.testing.assert_array_equal(contact.f.XY, contact.ref.POINTS)
    for time in contact.TIMES:
        states, target = contact.matched(time)
        for mat in ('analytic', 'table', 'neural'):
            output = target if mat == 'analytic' else contact.render(states, mat, table)
            yield time, mat, output[:, :, :3]


def main():
    print('time material assignment cycle_share limit_vs_direct split_vs_direct split_vs_cosine')
    print('  code bytes edge_RMS normal_vector_RMS')
    for time, mat, output in inputs():
        for incoming in (False, True):
            fraction, rows = measure(output, incoming)
            def versus(a, b):
                return compare(rows[a][1], rows[b][1])
            print(time, mat, 'in' if incoming else 'out',
                  'NA' if fraction is None else f'{fraction:.9f}',
                  versus('Limit', 'Direct'), versus('Split', 'Direct'), versus('Split', 'Cosine'))
            for label, (size, edge, normal) in rows.items():
                print(' ', label, size if label in ec.LAYOUT else '-', f'{edge:.12f}', f'{normal:.12f}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
