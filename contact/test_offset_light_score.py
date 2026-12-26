"""Only invented vectors. Verify missing signal, spurious signal and masking."""
from math import sqrt
import numpy as np
from offset_light_score import score

inside = np.array([True,False])
fields = np.zeros((2,2,2,4))
fields[...,2] = 1
fields[...,3] = .3
assert score(fields,inside)[1:] == (0,0,0,0)
c = 1/sqrt(2)
b = (1+c+c*c)/3
a = (1-b)/2
for x in (.001,-.001):
    z = sqrt(1-x*x)
    fields[1,1,0,:3] = (x,0,z)
    bound,d,q,error,gap = score(fields,inside)
    expected = sqrt(a*x*x+b*(1-z)**2)
    assert abs(d-expected)<1e-15
    if x>0:
        assert q==0 and error==d and gap==0
    else:
        assert abs(q-2*sqrt(a/(255**2+2)))<1e-15 and gap>0
    np.testing.assert_allclose(score(fields[::-1],inside),(bound,d,q,error,gap),rtol=0,atol=1e-15)
    np.testing.assert_allclose(score(fields,np.ones(2,dtype=bool))[1:],
                               np.array([d,q,error,gap])/sqrt(2),rtol=0,atol=1e-15)
try:
    score(fields,~inside)
except AssertionError:
    pass
else:
    raise AssertionError('Accepted effect outside mask')
print('Invented normal projections, reversal, mask and RMS checks passed.')

# Independent scalar check. Pythagorean normals vary in both transverse axes.
from fractions import Fraction
from math import fsum, hypot
fields[0,0,0,:3] = (0,0,1)
fields[0,1,0,:3] = (3/5,0,4/5)
fields[1,0,0,:3] = (0,-5/13,12/13)
fields[1,1,0,:3] = (2/7,3/7,6/7)


def decode(row):
    ints = [2*int((Fraction(float(x))+1)*255/2+Fraction(1,2))-255 for x in row]
    return tuple(x/hypot(*ints) for x in ints)


def scalar(rows):
    return [fsum((v,-w,-x,y)) for v,w,x,y in zip(*rows)]


normals = fields[:,:,0,:3].reshape(4,3)
reconstructed = list(map(decode,normals))
delta,stored = scalar(normals),scalar(reconstructed)
residual = [v-w for v,w in zip(stored,delta)]
lower = min((z-hypot(x,y))/sqrt(2) for x,y,z in [*normals,*reconstructed])
signal,rounded,distortion = [sqrt(a*(x*x+y*y)+b*z*z) for x,y,z in (delta,stored,residual)]
np.testing.assert_allclose(score(fields,inside),
                           (lower,signal,rounded,distortion,distortion-signal),rtol=0,atol=1e-15)
print('Scalar two-axis check passed.')
