"""Pointwise cancellation for scalar absolute error."""
import numpy as np


def credit(s,r):
    opposite = ((s<0)&(r>0)) | ((s>0)&(r<0))
    return np.where(opposite, 2*np.minimum(abs(s),abs(r)), 0)


def terms(y,x,n,l):
    s = x-y
    cn,cl = credit(s,n-x),credit(s,l-x)
    for c,z in ((cn,n),(cl,l)):
        reduced = abs(s[:,::63])+abs(z[:,::63]-x[:,::63])-abs(z[:,::63]-y[:,::63])
        np.testing.assert_allclose(c[:,::63],reduced,rtol=0,atol=1e-10)
    bn,bl,tn,tl = abs(n-x),abs(l-x),abs(n-y),abs(l-y)
    np.testing.assert_allclose(tn-tl,bn-bl-cn+cl,rtol=0,atol=1e-10)
    return bn,bl,tn,tl,cn,cl
