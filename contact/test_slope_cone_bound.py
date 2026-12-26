"""Check the derivative bound on a synthetic grid, without fitted surfaces."""
from math import sqrt
import numpy as np
from offset_light import lamps

b = (1.5+sqrt(.5))/3
a = (1-b)/2
assert b-2*a-b/8>0
factor = sqrt((a+b/8)/(1+1/8)**2)
light = np.stack(list(lamps()))/sqrt(8)
for x,y in np.ndindex(33,33):
    v = np.array([(x-16)/64,(y-16)/64,1.])
    r = np.linalg.norm(v)
    n = v/r
    assert min(light@n)>0
    jac = (np.eye(3)-np.outer(n,n))[:,:2]/r
    s = np.linalg.svd(light@jac,compute_uv=False)[0]
    u = v[0]**2+v[1]**2
    upper = sqrt(a+b*u)/(1+u)
    assert s <= upper+1e-14 and upper <= factor+1e-14
ten = factor*sqrt(2)/(2*511)
nine = factor*sqrt(2)/(2*255)
print('Cone factor, ten-bit and nine-bit upper bounds',factor,ten,nine)
assert ten<.00059<.000749<.000966<nine
