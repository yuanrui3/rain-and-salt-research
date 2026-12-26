import numpy as np
from floor_bound import distances,floor

rough = np.array([[[0.],[.25]],[[1.],[.25]],[[.5],[.25]],[[.5],[1.]]])
d = distances(rough)
assert floor(d,0,1,[3,2,1,0])==(.5,.5,2)
assert floor(d,0,1,[0,1])==(.5,1.,0)
assert floor(d,0,1,[3,0,1])==(.5,.75,3)
assert floor(d,2,2,[2])==(0.,0.,2)
assert d[0,1]==1 and d[2,3]==.75
# The midpoint of two orthogonal unit vectors need not be a unit vector.
n = np.array([[[1.,0.,0.]],[[0.,1.,0.]],[[.6,.8,0.]]])
half,lower,c = floor(distances(n),0,1,[0,1,2])
assert c==2 and half<lower and abs(lower-np.sqrt(.8))<1e-15
for bad in [[],[1],[-1,0,1],[0,1,4]]:
    try:
        floor(d,0,1,bad)
    except ValueError:
        continue
    raise AssertionError('Invalid support accepted')
print('PASS reachable midpoint, missing symbol, distinct sites and unit normals')
