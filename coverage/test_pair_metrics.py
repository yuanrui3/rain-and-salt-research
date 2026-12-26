"""Constructed cases. No storm data."""
from pair_metrics import drift, transitions
import numpy as np


def test():
    x = np.zeros((2,4,2,3))
    x[0,2,0] = [3,4,0]
    x[1,0] = x[1,2] = [1,2,3]
    x[1,1] = x[1,3] = [4,5,6]
    np.testing.assert_allclose(drift(x)[0], [5/np.sqrt(2), 0])
    np.testing.assert_allclose(drift(x[:,:,:,:1])[0], [3/np.sqrt(2), 0])
    # A common schedule effect must cancel between histories.
    x[:,2:] += 4
    np.testing.assert_allclose(drift(x)[0], [5/np.sqrt(2), 0])
    edge = np.nextafter(1e-9, np.inf)
    ref = [-edge, edge, 1e-9, -1e-9, 0, edge]
    grid, a = transitions(ref, [edge, -edge, -edge, edge, 0, -edge])
    np.testing.assert_array_equal(grid, [[0,0,1],[1,1,1],[2,0,0]])
    _, b = transitions(ref, [0, -edge, 0, 0, 0, edge])
    assert a == {0,1,5} and b == {1} and len(a | b) == 3 and len(a & b) == 1
    with np.testing.assert_raises(ValueError):
        transitions([np.nan], [0])
    with np.testing.assert_raises(ValueError):
        drift(x[:,:3])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
