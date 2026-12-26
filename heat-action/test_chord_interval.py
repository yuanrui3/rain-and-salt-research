"""Independent Cartesian extrema and a pair of indistinguishable endpoint scores."""
from chord_interval import contrast_bounds,fixed_frame
from math import cos,sin,pi,sqrt,hypot,dist
from random import Random


def dot(x,y):
    return sum(u*v for u,v in zip(x,y))


def linear(a,x,b,y):
    return tuple(a*u+b*v for u,v in zip(x,y))


def check(theta,a,b):
    # Use inward axes p,q. Vary the first error azimuth. The second axis
    # projection z of that direction sweeps [center-radius,center+radius].
    p,q = (0.,0.,1.),(sin(theta),0.,cos(theta))
    start,end = linear(-1,p,0,p),linear(-1,q,0,q)
    values = contrast_bounds(theta,a,b)
    assert dist(values,fixed_frame(start,end,a,b))<2e-12
    assert dist(values,contrast_bounds(theta,b,a))<2e-12
    assert abs(a-b)-2e-12<=values[0]<=values[1]+2e-12<=a+b+4e-12
    if a*b==0:
        assert values==(a+b,a+b)
        return
    c,d = a/2,b/2
    r,s = sqrt(1-c*c),sqrt(1-d*d)
    center,radius = c*q[2],r*q[0]
    for i,sign in enumerate([1,-1]):
        # The largest dot product is attained at z=d when reachable,
        # the smallest at z=-d. Otherwise clip to the reachable interval.
        goal = sign*d
        if goal<=center-radius or radius<1e-15:
            t = -1.
        elif goal>=center+radius:
            t = 1.
        else:
            t = (goal-center)/radius
        direction = (r*t,r*sqrt(max(0.,1-t*t)),c)
        projection = dot(direction,q)
        tangent = linear(1,direction,-projection,q)
        length = hypot(*tangent)
        if length<1e-12:
            tangent = (0.,1.,0.)
        else:
            tangent = tuple(v/length for v in tangent)
        other = linear(d,q,sign*s,tangent)
        first,last = linear(1,start,a,direction),linear(1,end,b,other)
        assert abs(hypot(*first)-1)<2e-11 and abs(hypot(*last)-1)<2e-11
        assert abs(dist(start,first)-a)<2e-11 and abs(dist(end,last)-b)<2e-11
        original,prediction = linear(1,end,-1,start),linear(1,last,-1,first)
        assert abs(dist(original,prediction)-values[i])<2e-11


cases = 0
for t in (0,pi/3,pi/2,pi):
    for a in (0,0.1,1,sqrt(2),2):
        for b in (0,0.1,1,sqrt(2),2):
            check(t,a,b)
            cases += 1
rng = Random(361)
for _ in range(1500):
    check(pi*rng.random(),2*rng.random(),2*rng.random())
    cases += 1

for args in [(0,-1,1),(0,2.01,0),(4,0,1),(0,0,float('nan'))]:
    try:
        contrast_bounds(*args)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid angles or chords accepted')
print('PASS',cases,'geometric intervals, Cartesian extremizers, symmetry and invalid inputs')

# An error chord a at each of two opposed targets leaves unavoidable
# discrepancy a². Two completely flipped predictions have a single score.
from math import isclose
for a in (1e-6,1e-12,1e-17,1e-40,1e-120):
    assert isclose(contrast_bounds(pi,a,a)[0],a*a,rel_tol=2e-15)
    low,high = contrast_bounds(a,2,2)
    assert low==high and isclose(high,4*sin(a/2),rel_tol=2e-15)
    # Recover a tiny antipodal deficit from actual axes, even when the
    # individual angle would round to pi.
    u,v = (0.,0.,1.),(sin(a),0.,-cos(a))
    assert fixed_frame(u,v,a,a)[0]<=a*a*1e-12
print('PASS 15 near-singular checks, including flipped predictions at tiny separation')

# Two distinct reference inputs allow separate deterministic predictions.
u,v = (3/5,0.,4/5),(-3/5,0.,4/5)
for e,f,want in [
        ((0.,sqrt(15)/10,-1/10),(0.,sqrt(15)/10,-1/10),0.),
        ((-2/15,4*sqrt(2)/15,0.),(2/15,-4*sqrt(2)/15,0.),4/5)]:
    x,y = linear(1,u,1,e),linear(1,v,1,f)
    assert x[2]>0 and y[2]>0
    assert abs(hypot(*x)-1)<1e-15 and abs(hypot(*y)-1)<1e-15
    assert abs(dist(x,u)-.4)<1e-15 and abs(dist(y,v)-.4)<1e-15
    assert abs(dist(linear(1,y,-1,x),linear(1,v,-1,u))-want)<1e-15
assert dist(fixed_frame(u,v,.4,.4),(0.,.8))<1e-15
assert abs(contrast_bounds(0,.4,.4)[1]-.8*sqrt(.96))<1e-15
print('PASS common and opposed errors on upper hemisphere with identical endpoint scores')

from math import nextafter
levels = [0.,1e-120,1e-40,1e-20,1e-16,1e-13,1e-7,.1,.3,1.,sqrt(2),1.99,nextafter(2.,0.),2.]
count = 0
for a in levels:
    for b in levels:
        for theta in levels+[pi-x for x in levels]+[pi/2]:
            lo,hi = contrast_bounds(theta,a,b)
            assert abs(a-b)<=lo<=hi<=a+b
            count += 1
print('PASS',count,'extreme and ordinary chord range checks')
