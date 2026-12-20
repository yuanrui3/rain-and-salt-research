"""Synthetic scalar and vector fields only. No contact measurements."""
import numpy as np

from direct import sample, verify
from geometry import Bounds, GRID, MODES, preference


def reject(func, *args):
    try:
        func(*args)
    except ValueError:
        return
    raise AssertionError('invalid input accepted')


def test():
    z = np.zeros((2, 17, 13, 1))
    ramp = z.copy()
    ramp[1, :, :, 0] = np.arange(-8, 9)[:, None]
    one = z.copy()
    one[1] = 1.
    # The mean x coordinate is zero. Difference of mean squared losses
    # is exactly 1-2*dx. A tie occurs first at dx=1/2.
    exact = Bounds(one, z, ramp)
    verify((one, z, ramp), exact)
    for mode in MODES:
        assert exact.crossing(mode) == f'{GRID//2-1}:{GRID//2}'
        assert exact.values(mode, GRID) == (-1., 3.)
        assert preference(*exact.integers(mode, GRID//2)) == 'touches_zero'
        assert preference(*exact.integers(mode, GRID)) == 'both_signs'
    equal = np.repeat(ramp[1:], 2, axis=0)
    shared = Bounds(one, z, equal)
    verify((one, z, equal), shared)
    assert shared.crossing('common') == 'through_one'
    assert shared.values('separate', GRID) == (-3., 5.)
    assert shared.crossing('separate') == f'{GRID//4-1}:{GRID//4}'
    assert Bounds(z, z, equal).crossing('common') == 'tie'
    rng = np.random.default_rng(732)
    for size in (1, 3):
        fields = [rng.uniform(-.75, .75, (2, 17, 13, size)) for _ in range(3)]
        verify(fields, Bounds(*fields))
    for k in (-1, GRID+1, .5):
        reject(exact.integers, 'local', k)
    reject(exact.integers, 'absent', 0)
    reject(sample, one[1], (0, 1.01))
    reject(sample, one[0], (0, float('nan')))
    reject(Bounds, one[:-1], z, ramp)
    reject(Bounds, z, z, z+float('inf'))
    reject(Bounds, z, z, z+float('nan'))
    print('PASS affine scalar crossings, branch shifts, vector fields and invalid inputs')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
