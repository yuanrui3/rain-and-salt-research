"""Test readout decisions with unrelated, invented response values."""
from itertools import product
import numpy as np
from readout import compare, distances, TOL
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from report_readout import report, summary
from check_readout import check


def scalar_cases():
    n = 0
    for a, b, c, d in product(range(4), repeat=4):
        m, u = min(abs(a-b), abs(c-d)), min(abs(x-y) for x in (a,c) for y in (b,d))
        for middle in range(4):
            obs = np.array([[a,b,0,0,0], [c,d,0,middle,4]])[:, :, None]
            result = distances(obs)
            # Enumerate integer points in doubled coordinates at each radius.
            for r in range(5):
                overlap = False
                for x, z in product(range(7), repeat=2):
                    batch = abs(x-2*a)<=r and abs(z)<=r or abs(x-2*c)<=r and abs(z-2*middle)<=r
                    spaced = abs(x-2*b)<=r and abs(z)<=r or abs(x-2*d)<=r and abs(z-2*middle)<=r
                    if batch and spaced:
                        overlap = True
                        break
                if overlap:
                    break
            assert overlap
            np.testing.assert_array_equal(result, [m, u, u, r, m])
            n += 1
    return n


def vector_cases():
    # Only the third coordinate distinguishes the reference, and only the
    # first distinguishes the target. The response index must stay fixed.
    obs = np.zeros((2,5,3))
    obs[:, :2, 0] = [[0, 1], [1, 0]]
    obs[1, 3, 2] = .25
    np.testing.assert_array_equal(distances(obs), [1, 0, 0, .25, 0])
    for bad in [obs[:, :4], obs[..., :2], obs+np.nan]:
        try:
            distances(bad)
        except ValueError:
            continue
        raise AssertionError('invalid values accepted')


def stub(power):
    def evaluate(uv, x):
        v = np.broadcast_to(x, (len(uv),))**power
        return np.column_stack((v, v*0, v*0, v))
    return evaluate


def spatial_control():
    # With an affine local readout x*u, the two patterns cancel when
    # registered. Shifting only the lighter site leaves a known contrast.
    def tilted(uv, x):
        v = uv[:, 0]*x
        return np.column_stack((v*0, v, v*0, v))

    cases = list(compare({'base':stub(1), 'reference':tilted, 'neural':tilted}))
    for shift, _, rows in cases:
        np.testing.assert_allclose(rows, shift*(55/62-.5)/9, atol=TOL, rtol=0)


def controls():
    cases = np.array([[4, 1, 1, 4, 2], [5, 1, 1, 2, 4], [3, 3, 3, 3, 3],
                      [4, 0, 0, TOL/2, 0], [2, 0, 0, 2, 0]])
    assert summary(cases) == (3, 4, 2, 1, 2, 2)
    result = list(compare({'base':stub(1), 'reference':stub(1), 'neural':stub(2)}))
    assert len(result) == 4
    for _, _, rows in result:
        assert rows.shape == (16, 5) and np.max(abs(rows)) <= TOL
    result = list(compare({'base':stub(1), 'reference':stub(2), 'neural':stub(2)}))
    for _, _, rows in result:
        np.testing.assert_allclose(rows, 70/2883, atol=TOL, rtol=0)


def table_checks():
    # Exercise the entire independent report parser without opening the model.
    def scalar(learned, u, v, frost):
        x = frost**2
        return x, 0., 0., x

    output = StringIO()
    with redirect_stdout(output):
        report(compare({'base':stub(1), 'reference':stub(2), 'neural':stub(2)}))
    table = output.getvalue().splitlines()
    with patch('check_readout.sample', scalar):
        check(table)
        for line, index in [(2,0),(3,5),(18,3),(20,2),(83,4)]:
            corrupt = table.copy()
            fields = corrupt[line].split()
            fields[index] = '7'
            corrupt[line] = ' '.join(fields)
            try:
                check(corrupt)
            except AssertionError:
                continue
            raise AssertionError('altered report accepted')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    vector_cases()
    spatial_control()
    table_checks()
    controls()
    print(scalar_cases(), 'scalar checks, vector checks and artificial controls passed')
