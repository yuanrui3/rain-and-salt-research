"""Check interval endpoints independently with geometric and floating controls."""
from itertools import product
from math import radians, sin, cos, sqrt, pi
import numpy as np

from tilt import bracket, paired, ri, LIMITS


def unit(theta,azimuth):
    t,p = radians(theta),radians(azimuth)
    return np.array([sin(t)*cos(p),sin(t)*sin(p),cos(t)])


LIGHT = unit(30,0)
VIEWS = (unit(45,0),unit(70,60))


def geometry(normal, ray):
    half = ray+LIGHT
    half /= np.linalg.norm(half)
    return normal@ray, (normal@half)**2


def cover(limit):
    if not limit:
        yield np.array([[0.,0.,1.]])
        return
    r = sin(radians(limit))
    for i,j in product(range(-6,6),repeat=2):
        x,y = (i,i+1),(j,j+1)
        near = min(a*a+b*b for a,b in product(x,y))
        far = max(a*a+b*b for a,b in product(x,y))
        if near>36:
            continue
        z = (sqrt(1-r*r*near/36),sqrt(1-r*r*min(36,far)/36))
        yield np.array([(a*r/6,b*r/6,c) for a,b,c in product(x,y,z)])


def probes(limit):
    yield unit(0,0)
    if limit:
        for i in range(16):
            yield unit(limit*.99,i*22.5)


def check_cells(limit):
    # Test actual unit normals, not just corners of the enclosing boxes.
    boxes = list(ri.cells(limit))
    xyz = np.array(boxes,dtype=float)/float(ri.S)
    results = np.array([paired(b) for b in boxes],dtype=float)/float(ri.S)
    for fraction,az in product((0,.25,.5,.75,1),range(0,360,5)):
        n = unit(limit*fraction,az)
        inside = ((xyz[:,:,0]-2e-14<=n)&(n<=xyz[:,:,1]+2e-14)).all(axis=1)
        assert inside.any()
        actual = np.array([x for ray in VIEWS for x in geometry(n,ray)])
        assert (results[inside,:,0] <= actual+2e-14).all()
        assert (actual <= results[inside,:,1]+2e-14).all()


def finite(limit,upper):
    grid = np.linspace(0.,1.,2049)
    def p(ray,corners,larger):
        v,h = geometry(corners,ray)
        # Half and view are in the first octant for this fixed pair. The
        # extrema of both scalar products occur at the same box corners.
        v,h = (max(v),min(h)) if larger else (min(v),max(h))
        return (1+(grid-1)*h)**2*(v+np.sqrt(v*v*(1-grid)+grid))
    support = cover(limit) if upper else (n[None,:] for n in probes(limit))
    best = 1.
    for corners in support:
        a,b = [p(ray,corners,large) for ray,large in zip(VIEWS,(False,True))]
        best = max(best,float(np.max(b[1:]/a[:-1] if upper else b/a)))
    return best


def direct(limit,witness):
    if witness is None:
        return 1.
    index,k = witness
    n = list(probes(limit))[index]
    a = k/2048
    def lobe(view):
        v,h = geometry(n,view)
        u = n@LIGHT
        if a == 0:
            return 1/((1-h)**2*v)
        def smith(c):
            return 2/(1+sqrt(1+a*(1/(c*c)-1)))
        distribution = a/(pi*(1+(a-1)*h)**2)
        return distribution*smith(u)*smith(v)/(4*u*v)
    return lobe(VIEWS[0])/lobe(VIEWS[1])


def validate():
    bounds = {}
    for limit in LIMITS:
        check_cells(limit)
        lo,hi,w,box = bracket(limit)
        assert all(prev[0] <= hi for prev in bounds.values())
        assert abs(float(lo)-finite(limit,False)) < 1e-9
        assert abs(float(hi)-finite(limit,True)) < 1e-9
        assert abs(float(lo)-direct(limit,w)) < 1e-9
        bounds[limit] = lo,hi,w,box
    return bounds
