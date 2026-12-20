"""Manufactured targets only. No calls to the film experiment."""
from fractions import Fraction as Q
import numpy as np

from direct import sample
from geometry import GRID, MODES
from precision import allowance, certified_limit, certify, max_difference, paired, replay


def test():
    zero = np.zeros((2, 17, 13, 1))
    one = zero.copy()
    one[1] = 1.
    eps = Q(1, 64)
    shift = zero.copy()
    shift[0] = -float(eps)
    shift[1] = float(eps)
    assert max_difference(shift, zero) == eps
    assert allowance(one, zero, eps) == 4*eps
    assert allowance(one, one, eps) == 0
    # A perturbation on the outer ring of a prediction has no weight.
    edge = one.copy()
    edge[:, 0] = 999.
    assert allowance(edge, one, eps) == 0
    xyz = np.concatenate((one, -one, 2*one), axis=-1)
    assert allowance(xyz, 0*xyz, eps) == 16*eps

    ramp = zero.copy()
    ramp[1, :, :, 0] = np.arange(-8, 9)[:, None]
    half = GRID//2
    earlier = half-GRID//32
    before, after = f'{half-1}:{half}', f'{earlier-1}:{earlier}'
    for mode in MODES:
        # The reference moves 2*eps, attaining the full 4*eps change.
        a = replay((one, zero, zero), mode, (0, GRID))
        b = replay((one, zero, shift), mode, (0, GRID))
        for i in (0, GRID):
            assert a[i] == (1, 1) and b[i] == (1-4*eps, 1-4*eps)
        null = paired((one, one, ramp), (one, one, ramp+shift), 0, mode, 'tie', 'tie')
        assert null[:9] == ['tie','tie','yes','tie','tie','tie','0','0','0']
        # A tiny change can dislodge an exact tie on the dyadic grid.
        trial = paired((one, zero, ramp), (one, zero, ramp+shift), 4*eps,
                       mode, before, after)
        assert trial[:9] == [before, after, 'unresolved', 'second','second',
                             'both_signs','6','0','6']
        try:
            paired((one, zero, ramp), (one, zero, ramp+shift), 3*eps, mode, before, after)
        except AssertionError:
            pass
        else:
            raise AssertionError('insufficient bound accepted')
    # x is exactly on a cell edge and y is interior.
    field = np.arange(17*13).reshape(17,13,1)
    expected = (3*field[2:,1:-1]+field[2:,2:])/4
    np.testing.assert_array_equal(sample(field, (1., .25)), expected)
    assert certify((-eps, eps), eps) == 'unresolved'
    assert certify((eps, 2*eps), eps) == 'unresolved'
    assert certify((-2*eps, -eps), eps) == 'unresolved'
    assert certify((-2*eps, 2*eps), eps) == 'both_signs'
    assert certify((0, 0), eps) == 'unresolved'
    status = {0: (1,1), GRID: (eps, 2*eps)}
    assert certified_limit(status, 'through_one', eps/2)
    assert not certified_limit(status, 'through_one', eps)
    status = {0: (1,1), 4: (2*eps, 1), 5: (-eps, 2*eps)}
    assert certified_limit(status, '4:5', eps)
    assert not certified_limit(status, '4:5', 3*eps/2)
    print('PASS factor four, vector sum, null, crossing, sharp margins and cell edge')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
