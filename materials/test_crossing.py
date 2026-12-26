"""Invented values only. No trained model or calibration inputs."""
import numpy as np
from crossing import classify, paired


def test():
    ref = [[.25, .25], [.5, .5]]
    # Opposite errors cancel before taking absolute values if ordered wrongly.
    quadratic = [[.25, .25], [.25, .75]]
    # Equal offsets at both endpoints must cancel.
    linear = [[.375, .375], [.625, .625]]
    np.testing.assert_array_equal(paired(ref, quadratic, linear), [.25, 0])
    np.testing.assert_array_equal(paired(ref, linear, quadratic), [0, .25])
    phase = np.full((4, 4), -.01)
    phase[1, :] = .01
    assert classify(phase) == 'phase'
    assert classify(phase.T) == 'location'
    assert classify(-phase) == 'mixed'
    for i, j in np.ndindex(4, 4):
        trial = phase.copy()
        trial[i,j] *= -1
        assert classify(trial) == 'mixed'
        trial[i,j] = np.copysign(1e-10, phase[i,j])
        assert classify(trial) == 'mixed'
        trial[i,j] = np.nextafter(trial[i,j], phase[i,j])
        assert classify(trial) == 'phase'
    with np.testing.assert_raises(ValueError):
        classify(phase[:3])
    with np.testing.assert_raises(ValueError):
        classify(phase * np.nan)
    with np.testing.assert_raises(ValueError):
        paired([], [], [])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
