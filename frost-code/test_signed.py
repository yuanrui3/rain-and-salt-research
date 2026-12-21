"""Small fixed signed-response examples, without accessing the pond model."""
import numpy as np
from bounds import analysis, verify_pairs, decide, close, LIMIT, TOL


def toy(rough, slope=None):
    out = np.zeros((5, 4, 1, 4))
    for k in range(5):
        g = k/4
        out[k, :, 0, 3] = .1+g*np.array(rough)*LIMIT
        out[k, :, 0, 2] = 1.
        if slope is not None:
            out[k, :, 0, 0] = g*np.array(slope)
            out[k, :, 0, :3] /= np.linalg.norm(out[k, :, 0, :3], axis=1)[:, None]
    return out


def check(field, expected, flags):
    for alternate in [True, False]:
        result = analysis(field[-1], alternate)
        close(result[4], np.array(expected)*LIMIT)
        assert decide(result[4]) == flags
        observed = verify_pairs(field, field.copy(), result)
        assert observed <= result[4][2]+TOL


def multisite():
    # Different sites have opposite residual signs. Using a global range
    # would reject both even though each site separately passes.
    m, n = 3, 34
    values = np.zeros((5, n, m, 4))
    values[..., 2] = 1.
    values[..., 3] = .2
    for j in range(5):
        g = j/4
        base = .01*(np.arange(n)//2)
        values[j, :, :, 3] += g*base[:, None]
        values[j, 1, 0, 3] += g*.75*LIMIT
        values[j, 33, 2, 3] -= g*.875*LIMIT
    result = analysis(values[-1])
    assert np.ptp(result[1][..., 3]) > LIMIT
    close(result[3], [.75*LIMIT, 0., .875*LIMIT])
    assert decide(result[4]) == (True, True)
    assert verify_pairs(values, values.copy(), result) == 0.
    corrupted = values.copy()
    corrupted[2, 33, 2, 3] += .001
    try:
        verify_pairs(values, corrupted, result)
    except AssertionError:
        return
    raise AssertionError('a partial-mask discrepancy escaped the pair check')


def run():
    multisite()
    # Same-sign errors violate half the target but pass the response limit.
    a = toy([0., .75, 2., 2.75])
    check(a, [2., .75, 0.], (True, True))
    r = analysis(a[-1])[1]
    assert abs(r[..., 3]).max() > LIMIT/2
    # A single label for 0 and 2 erases a difference of two units.
    assert a[-1, 2, 0, 3]-a[-1, 0, 0, 3] > LIMIT
    check(toy([0., .75, 2., 1.25]), [2., 1.5, 0.], (True, False))
    check(toy([0., .1, .25, .5]), [.25, .25, 0.], (False, True))
    b = toy([0.]*4, [0., .001, .01, .011])
    values = analysis(b[-1])
    assert values[-1][0][-1] == 'normal' and decide(values[4]) == (True, True)
    assert verify_pairs(b, b.copy(), values) <= values[4][2]
    for v in (LIMIT, LIMIT+TOL/2, LIMIT-TOL/2):
        try:
            decide(np.array([v, 0., 0.]))
        except ValueError:
            continue
        raise AssertionError('failed to withhold')
    print('PASS shared and opposite errors, collision, normal separation and withholding')


if __name__ == '__main__':
    run()
