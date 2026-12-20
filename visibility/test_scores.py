"""Hand-calculated controls for the two RMS denominators."""
import numpy as np
from scores import verified


def test():
    v = np.zeros((2,2,2,4,3))
    v[0,0,1,0] = (3,4,0)
    np.testing.assert_allclose(verified(v), [5/4,5/np.sqrt(8)])
    v[0,1,1,0] = (3,4,0)
    np.testing.assert_allclose(verified(v), [5/np.sqrt(8),0])
    v[0,1,1,0] *= -1
    np.testing.assert_allclose(verified(v), [5/np.sqrt(8),10/np.sqrt(8)])
    for axis in (0,1,2,3,4):
        np.testing.assert_allclose(verified(np.flip(v,axis)),verified(v))
    np.testing.assert_allclose(verified(v[...,:1]), [3/np.sqrt(8),6/np.sqrt(8)])
    for bad in (v[:0],v[:,:1],v[:,:,:1],v[...,0],np.full_like(v,np.nan)):
        try:
            verified(bad)
        except ValueError:
            continue
        raise AssertionError('invalid field passed')


if __name__=='__main__':
    test()
    print('PASS scalar, vector, site, branch and paired RMS')
