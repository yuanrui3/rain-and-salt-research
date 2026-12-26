from itertools import product
from math import asin,cos,dist,hypot,pi,sin,sqrt
from cap_mean import scalar,orientation


def loss(p,x,y):
    return p*x*x+(1-p)*y*y


assert abs(scalar(.2,.6,.99,.3)-.3)<1e-15
assert abs(loss(.99,.1,.3)-.0108)<1e-16
values = [i/8 for i in range(9)]
n = 0
for a,b,p,r in product(values,repeat=4):
    if abs(a-b)>2*r:
        continue
    w = scalar(a,b,p,r)
    assert max(abs(w-a),abs(w-b))<=r
    # All possible unconstrained means and constraint limits are on the 1/64 grid.
    optimum = min(loss(p,t-a,t-b) for i in range(65)
                  if max(abs((t:=i/64)-a),abs(t-b))<=r)
    assert loss(p,w-a,w-b)==optimum
    n += 1
print('PASS',n,'exact binary roughness optima')


def normalize(v):
    return tuple(x/hypot(*v) for x in v)


directions = [normalize(v) for v in product((-1,0,1),repeat=3) if any(v)]
n = 0
for a,b in product(directions,repeat=2):
    angle = 2*asin(min(1,dist(a,b)/2))
    if not hypot(*(x+y for x,y in zip(a,b))):
        angle = pi
    radius = 2*sin(angle/4)
    for cap in (radius,(radius+2)/2,2.):
        for p in (0,.01,.25,.5,.75,.99,1):
            w = orientation(a,b,p,cap)
            obtained = loss(p,dist(w,a),dist(w,b))
            assert abs(hypot(*w)-1)<1e-13
            assert max(dist(w,a),dist(w,b))<=cap+1e-12
            assert obtained<=radius**2+1e-12
            mean = tuple(p*x+(1-p)*y for x,y in zip(a,b))
            if hypot(*mean)==0:
                expected = 2.
            else:
                t = normalize(mean)
                if max(dist(t,a),dist(t,b))<=cap+1e-14:
                    expected = 2-2*hypot(*mean)
                else:
                    near = 2*sin((angle-2*asin(cap/2))/2)
                    expected = loss(max(p,1-p),near,cap)
            assert abs(obtained-expected)<1e-12
            # Include candidates outside the plane spanned by the targets.
            for v in directions:
                if max(dist(a,v),dist(b,v))<=cap+1e-14:
                    assert obtained<=loss(p,dist(a,v),dist(b,v))+1e-12
            n += 1
print('PASS',n,'oriented pairs with constrained and free references')
for theta in (1e-15,1e-12,1e-7,.0005,.1,pi/2):
    a = (1.,0.,0.)
    b = (cos(theta),sin(theta),0.)
    for p in (.1,.5,.9):
        cap = 2*sin(.3*theta)
        w = orientation(a,b,p,cap)
        assert max(dist(a,w),dist(b,w))<=cap+1e-14
        assert dist(w,orientation(b,a,1-p,cap))<1e-13
for f,args in [(scalar,(0,1,.5,.49)),(scalar,(0,1,-1,1)),
               (orientation,((1,0,0),(-1,0,0),.5,1)),
               (orientation,((0,0,0),(0,1,0),.5,1))]:
    try:
        f(*args)
    except ValueError:
        continue
    raise AssertionError('Accepted infeasible or invalid input')
print('PASS small angles, exchange of labels and rejection checks')
