"""Controls use invented directions only."""
import numpy as np
from math import cos, sin, sqrt
from two_channel import measure, decode
from normal_cells import measure as baseline

assert measure([[0,0,1]])==(1,0,0.,0.,0.,0,0)
for row in ([0,0,0],[0,0,-1],[1,1,1],[np.nan,0,1]):
    with np.testing.assert_raises(ValueError):
        measure([row])
for k in (-128,128,0.1):
    with np.testing.assert_raises(ValueError):
        decode(0,k)
np.testing.assert_allclose(decode(90,90),[sqrt(.5),sqrt(.5),0],atol=1e-15)
assert measure([[sqrt(.5),sqrt(.5),0]])[5:]==(1,0)
rays = [[1,0,0],[cos(.02),0,sin(.02)]]
assert baseline(rays,'B')[:2]==(2,0)
c = measure(rays)
assert c[:2]==(1,1) and c[5:]==(0,2)
np.testing.assert_allclose(c[2:4],[.02,.02],rtol=0,atol=1e-14)
print('Pole, rim, overshoot, invalid directions and hidden tilt passed.')
