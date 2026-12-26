from math import atan2,cos,dist,hypot,pi,sin,sqrt
from itertools import product
from geodesic import normal,roughness,unit

directions = [unit(v) for v in product((-1,0,1),repeat=3) if any(v)]
for a,b in product(directions,repeat=2):
    w,r = normal(a,b)
    theta = 2*atan2(dist(a,b),hypot(*(x+y for x,y in zip(a,b,strict=True))))
    assert abs(r-2*sin(theta/4))<1e-12
    assert abs(hypot(*w)-1)<1e-14
    assert min(max(dist(a,v),dist(b,v)) for v in directions)>=r-1e-12

a = (1.,0.,0.)
for theta in (0.,1e-14,1e-8,1e-5,.4,pi/2):
    w,r = normal(a,(cos(theta),sin(theta),0.))
    assert abs(r-2*sin(theta/4))<=max(1e-28,r*1e-12)
assert abs(normal(a,(-1.,0.,0.))[1]-sqrt(2))<1e-15
assert roughness(.25,.75)==(.5,.25)
try:
    normal(a,(0.,0.,0.))
except ValueError:
    pass
else:
    raise AssertionError('Zero vector accepted')
print('PASS 676 direction pairs, antipodes, small angles and roughness')
