"""Illustrative cap sensitivity for a missing registered normal. No image inference."""
from itertools import product
from math import cos, dist, hypot, isclose, pi, sin, sqrt

UP = (0., 0., 1.)


def dot(a, b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def support(c, h):
    x, y, z = c
    if not 0 <= h <= 1:
        raise ValueError('invalid lower cap height')
    length = hypot(*c)
    if length == 0:
        return 0., UP
    if z >= h*length:
        return length, tuple(u/length for u in c)
    radius = sqrt(1-h*h)
    r = hypot(x,y)
    direction = (x/r,y/r) if r else (1.,0.)
    return h*z+radius*r, (radius*direction[0],radius*direction[1],h)


def interaction(values):
    a,b,c,d = values
    return tuple((z-w)-(x-y) for x,y,z,w in zip(a,b,c,d,strict=True))


def example(shared, h):
    # Predictions are signed interactions of attainable unit normals.
    v = sqrt(3)/2
    p = interaction([(-.5,0.,v),UP,(.5,0.,v),UP])
    q = interaction([UP]*4)
    ids = ('a','a') if shared else ('a','b')
    coeffs = {}
    for key, sign in zip(ids, (-1,1), strict=True):
        old = coeffs.get(key,(0.,0.,0.))
        coeffs[key] = tuple(k-2*sign*(x-y) for k,x,y in zip(old,p,q,strict=True))
    bounds = []
    for direction in (-1,1):
        value = dot(p,p)-dot(q,q)
        choices = {}
        for key, c in coeffs.items():
            term, choices[key] = support(tuple(direction*v for v in c),h)
            value += direction*term
        r = interaction([choices[ids[0]],UP,choices[ids[1]],UP])
        assert isclose(dist(p,r)**2-dist(q,r)**2, value, abs_tol=1e-12)
        bounds.append(value)
    return bounds


def run():
    # Independent feasible directions sampled at fixed heights and azimuths.
    checked = 0
    for h in (0.,.6,1.):
        for c in product((-2.,0.,1.),repeat=3):
            bound, n = support(c,h)
            assert isclose(hypot(*n),1.) and n[2] >= h-1e-14
            assert isclose(dot(c,n),bound,abs_tol=1e-12)
            for i,j in product(range(11),range(32)):
                z = h+(1-h)*i/10
                t, a = sqrt(1-z*z), j*pi/16
                assert dot(c,(t*cos(a),t*sin(a),z)) <= bound+1e-12
                checked += 1
    for shared, expected in ((False,(-2.2,4.2)),(True,(1.,1.))):
        values = example(shared,.6)
        assert all(isclose(x,y) for x,y in zip(values,expected,strict=True))
        print('shared' if shared else 'independent', *(f'{v:.1f}' for v in values))
    # Only the hidden reference is constrained as h varies.
    for h in (0., .6, .95, sqrt(15)/4, .99, 1.):
        lo, hi = example(False,h)
        width = 4*sqrt(1-h*h)
        assert isclose(lo,1-width,abs_tol=1e-12)
        assert isclose(hi,1+width,abs_tol=1e-12)
    assert example(False,.95)[0] < 0 < example(False,.99)[0]
    assert abs(example(False,sqrt(15)/4)[0]) < 1e-12
    print('PASS', checked, 'sampled inequalities and 81 attaining normals')


if __name__ == '__main__':
    run()
