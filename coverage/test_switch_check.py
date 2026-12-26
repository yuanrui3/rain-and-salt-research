"""Check axes with a single rotating normal and unrelated roughness."""
from math import sqrt
import numpy as np
from switch_check import scalar_normal
from pair_metrics import drift


def test():
    x = np.zeros((164,4,16,4))
    x[...,2] = 1
    x[0,2,:,3] = 0.75
    x[1,2,:,2] = -1
    assert scalar_normal(x) == 0
    # The original slice took three sites and left roughness attached.
    assert x[0,:,:3].shape == (4,3,4)
    assert np.linalg.norm(x[0,2,:3]-x[0,0,:3]) > 0
    for site in range(16):
        for cell in range(4):
            y = x.copy()
            y[0,cell,site,:3] = (1,0,0)
            assert scalar_normal(y) == sqrt(2)/4
            assert scalar_normal(y) == drift(y[:1,:,:,:3])[0][0]
    for invalid in (x[:,:,:3], x[...,:3], x.swapaxes(1,2)):
        with np.testing.assert_raises(ValueError):
            scalar_normal(invalid)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
