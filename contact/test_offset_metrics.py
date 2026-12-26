"""Invented response arrays, no material or footprint inputs."""
import numpy as np
from offset_metrics import residual,metrics,check,TOL

fields = np.zeros((2,2,4,4))
fields[1,1,0] = [.03,.04,0,-.02]
fields[1,1,1,3] = TOL
fields[1,1,2,0] = 2*TOL
fields[1,:,3,3] = .1
a,b = [True]*3+[False],[True,False,False,False]
delta = residual(fields)
np.testing.assert_array_equal(delta,-residual(fields[::-1]))
rough,normal,both = metrics(delta,a,b)
assert rough[2:]==(1,1) and normal[2:]==(2,1) and both==1
np.testing.assert_allclose([rough[0],normal[0]],[.01,.025],rtol=0,atol=1e-14)
assert check(fields,a,b)==(rough,normal,both)
assert not residual(fields[[1,1]]).any()
print('Invented offsets, threshold ties, signed reversal and scalar summation passed.')

from offset_metrics import verify
fake = np.zeros((2,2,4,4))
fake[...,2] = 1
fake[1,1,0,3] = TOL
assert verify(fake,fake.copy(),a,b)[0][2]==0
other = fake.copy()
other[1,1,0,3] += TOL/2
with np.testing.assert_raises(AssertionError):
    verify(fake,other,a,b)
print('A sub-tolerance component change crossing the decision boundary was rejected.')
