"""Invented site matrices, no forecast inputs."""
import numpy as np


def extrema(matrices,counts):
    weights = np.array(counts,dtype=float)/sum(counts)
    low = lambda m: np.linalg.eigvalsh(m)[...,0]
    sites = weights@low(matrices).mean(axis=1)
    surface = weights@low(matrices.mean(axis=1))
    common = low(np.average(matrices.mean(axis=1),axis=0,weights=weights))
    return sites,surface,common


a = np.diag([-1.,5.,3.])
b = np.diag([5.,-1.,3.])
c = np.eye(3)*2
np.testing.assert_allclose(extrema(np.array([[a,b],[c,c]]),[3,1]),[-.25,2,2])
np.testing.assert_allclose(extrema(np.array([[a,a],[b,b]]),[3,1]),[-1,-1,.5])
np.testing.assert_allclose(extrema(np.array([[c,c],[c,c]]),[3,1]),[2,2,2])
for theta in np.linspace(0,np.pi/2,41):
    v = np.array([np.cos(theta),np.sin(theta),0])
    assert abs(v@a@v-a[0,0])<=6*np.sin(theta)+1e-13
print('PASS unequal weights, two reversals, isotropy and projector bound')
