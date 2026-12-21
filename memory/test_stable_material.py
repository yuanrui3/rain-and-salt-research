"""Invented frost states, including reversals and empty groups."""
import unittest
import numpy as np
from stable_material import summarize


class Registration(unittest.TestCase):
    def test_material(self):
        rng = np.random.default_rng(155)
        x = rng.random((16,2,2))
        x[:4,1] = x[:4,0]
        x[4:8,:,1] = x[4:8,:,0]
        x[8:12] = [[0.,1.],[1.,0.]]
        x[12:] = [[0.,1.],[0.,0.]]
        mean,(_,chain,forced) = summarize(x,{8,9,10,11},set(range(8,16)))
        np.testing.assert_array_equal(mean(range(8)),[0.,0.])
        self.assertTrue((chain>0).all())
        np.testing.assert_allclose(3*chain,forced,rtol=0,atol=1e-14)
        self.assertTrue((mean([8])!=mean([9])).all())
        for altered in (x[:,::-1],x[:,:,::-1]):
            _,out = summarize(altered,set(),set(range(8,16)))
            np.testing.assert_array_equal(out[0],[0.,0.])
            np.testing.assert_allclose(out[2],forced,atol=1e-14,rtol=0)


if __name__=='__main__':
    unittest.main()
