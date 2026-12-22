"""Invented residuals only."""
import numpy as np


def spectrum(u,o):
    return np.linalg.eigvalsh((u.T@u-o.T@o)/len(u))


u = np.diag([3.,2.,1.])
o = np.diag([1.,1.,2.])
s = spectrum(u,o)
assert sum(s)>0 and s[0]<0
np.testing.assert_allclose(s,[-1.,1.,8/3])
q = np.eye(3)-2*np.ones((3,3))/3
np.testing.assert_allclose(spectrum(u@q,o@q),s,atol=1e-14,rtol=0)
assert spectrum(u,np.eye(3))[0]==0
assert spectrum(u,u/2)[0]>0
print('PASS reversal, rotation, tie and strict improvement')
