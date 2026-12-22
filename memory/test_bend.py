"""Constructed cylindrical frames and a negative minimum between samples."""
import numpy as np


def rotation(t):
    c,s = np.cos(t),np.sin(t)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])


def point(b,u,v):
    x = u-.5
    if b==0:
        return np.array([x,v,0])
    return np.array([np.sin(b*x)/b,v,-2*np.sin(b*x/2)**2/b])


for b in (0,1e-8,-1.,np.pi):
    r = rotation(.3*b)
    tangent = (point(b,.800001,.4)-point(b,.799999,.4))/2e-6
    np.testing.assert_allclose(tangent,r[:,0],atol=1e-9,rtol=0)
    np.testing.assert_allclose(r.T@r,np.eye(3),atol=1e-14)
    np.testing.assert_allclose(np.cross(*r.T[:2]),r[:,2],atol=1e-14)
np.testing.assert_allclose(point(0,.8,.4),[.3,.4,0])
d = np.diag([-.01,1.,2.])
def turn(t):
    r = rotation(t)
    return r@d@r.T
assert not np.allclose(turn(.5),d)
np.testing.assert_allclose(np.linalg.eigvalsh(turn(.5)),np.diag(d))
loss = lambda b: np.linalg.eigvalsh((turn(.5*b)+turn(-.5*b+.4))/2)[0]
sample = min(loss(0),loss(.8))
assert sample>0 and sample-2*.5**2*2.01*.8**2/8 <= loss(.4)<0
print('PASS frame, flat limit, invariant spectrum and hidden reversal')
