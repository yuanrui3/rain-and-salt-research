"""Paired endpoint squared residual identity."""
import numpy as np


def terms(a,b):
    def squared(x):
        return np.sum(x*x,axis=-1)
    assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
    direct=(squared(a)+squared(b))/2
    center=squared((a+b)/2)
    contrast=squared(a-b)
    np.testing.assert_allclose(direct,center+contrast/4,rtol=0,atol=1e-11)
    return direct,center,contrast


if __name__=='__main__':
    a=np.array([[1.,0.,0.],[2.,0.,0.],[3.,0.,0.]])
    b=np.array([[0.,1.,0.],[2.,0.,0.],[-3.,0.,0.]])
    np.testing.assert_array_equal(terms(a,b),[[1,4,9],[.5,4,0],[2,0,36]])
