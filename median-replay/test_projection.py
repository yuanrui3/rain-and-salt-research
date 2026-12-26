"""Compare one-bit projection with a single reachable target."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]/'return-risk'))
from cap_mean import scalar
from probability import weight

lo,hi,cap = Q(1,4),Q(3,4),Q(3,8)
for k in range(1,128):
    fraction = Q(k,128)
    for a,b in ((lo,hi),(hi,lo)):
        true,code = weight(Q(0),Q(1),fraction,fraction,1)
        median = a if fraction>=Q(1,2) else b
        assert (a if code else b)==median
        display = Q(scalar(float(a),float(b),code,float(cap)))
        assert display not in (a,b)
        def risk(x):
            return true*(x-a)**2+(1-true)*(x-b)**2
        p = max(true,1-true)
        assert risk(display)-risk(median)==(8*p-7)/64
        assert max(abs(display-a),abs(display-b))==cap<abs(a-b)
print('PASS 254 cap projections, including both directions, ties and sign reversal')

n = 0
for j in range(1,17):
    d = Q(j,16)
    for k in range(8,16):
        radius = d*k/16
        h = d-radius
        projected = Q(scalar(0.,float(d),1,float(radius)))
        assert projected==h
        cross = (d+radius)/(2*d)
        for i in range(32,64):
            p = Q(i,64)
            change = p*projected**2+(1-p)*((projected-d)**2-d**2)
            assert change==h*h-2*(1-p)*d*h
            assert (change<0)==(p<cross) and (change==0)==(p==cross)
            n += 1
print('PASS',n,'exact scalar crossover checks across gaps and caps')

from cap_mean import orientation
from math import cos,sin,pi,dist,sqrt

u = (1.,0.,0.)
count = 0
for j in range(1,24):
    theta = j*pi/24
    v = cos(theta),sin(theta),0.
    chord = dist(u,v)
    for i in range(8,16):
        cap = 2*sin(i*theta/32)
        z = orientation(u,v,1.,cap)
        h = 2*sin((16-i)*theta/32)
        assert abs(dist(z,u)-h)<1e-13 and abs(dist(z,v)-cap)<1e-13
        cross = (chord**2-cap**2)/(chord**2-cap**2+h*h)
        for p in (cross-.01,cross,cross+.01):
            if not .5<=p<=1:
                continue
            delta = p*dist(u,z)**2+(1-p)*(dist(v,z)**2-chord**2)
            assert abs(delta-(p-cross)*(chord**2-cap**2+h*h))<1e-13
            count += 1
v = (0.,1.,0.)
z = orientation(u,v,1.,1.)
assert abs(dist(z,u)**2-(2-sqrt(3)))<1e-14
assert 1/(3-sqrt(3))<.82<(sqrt(2)+1)/(2*sqrt(2))
assert .82*dist(u,z)**2+.18*(dist(v,z)**2-2)>0
print('PASS',count,'normal crossover checks and scalar-sign counterexample')
