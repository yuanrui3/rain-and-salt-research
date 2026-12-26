"""Use Cartesian target vectors, including exact antipodes and tiny rotations."""
from math import cos,sin,pi,hypot,dist
from normal_cost import losses,aggregate

n = 0
for i in range(101):
    p = i/100
    for theta in [0.,1e-13,1e-9,1e-5,pi/3,pi/2,pi-1e-7,pi]:
        u = (1.,0.)
        v = (cos(theta),sin(theta)) if theta!=pi else (-1.,0.)
        center = (p+(1-p)*v[0],(1-p)*v[1])
        norm = hypot(*center)
        direction = tuple(c/norm for c in center) if norm else (0.,1.)
        def risk(point):
            return p*dist(u,point)**2+(1-p)*dist(v,point)**2
        a,f,m = losses(p,dist(u,v),True,hypot(1+v[0],v[1]))
        assert abs(a-risk(center))<1e-14
        assert abs(f-risk(direction))<1e-14
        assert abs(m-min(risk(u),risk(v)))<1e-14
        n += 1
assert losses(.5,1e-13,True,2.)[1]>0
assert losses(.5,1.,False)==(.25,.25,.5)
a,f,m,var = aggregate([(.5,.5,2.,0.),(.5,.5,0.,2.)])
assert (a,f,m,var)==(.5,1.,1.,1.) and f-a-f*f/4==var/4
print('PASS',n,'normal comparisons and noncommuting pooled correction')
