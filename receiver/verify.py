"""Independent spherical geometry, arithmetic and extrema checks."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
import math
import numpy as np

import cone


def verify_trig():
    # Independent high-precision cosine series on the unreduced angle.
    with localcontext() as ctx:
        ctx.prec = 90
        p = D('3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628')
        lo,hi = cone.pi()
        assert lo < F(p) < hi
        angles = [0,30,45,60,70,90,180]
        angles.extend(F(45*i,2) for i in range(16))
        for g in cone.RADII:
            angles.extend((g,g*F(99,100)))
        for angle in angles:
            for a in (angle,90-angle):
                x = D(a.numerator)*p/(180*a.denominator)
                term = total = D(1)
                for j in range(1,90):
                    term *= -x*x/(2*j*(2*j-1))
                    total += term
                l,h = cone.cos(a)
                assert l-D('1e-35') <= total*cone.S <= h+D('1e-35')


def boxes(g):
    # Normalized integer square. Retain every cell that intersects the unit disk.
    if not g:
        return [((0.,0.),(0.,0.),(1.,1.))]
    r = math.sin(math.radians(g))
    result = []
    for i,j in product(range(-6,6),repeat=2):
        inner = min(i*i,(i+1)**2)+min(j*j,(j+1)**2)
        outer = max(i*i,(i+1)**2)+max(j*j,(j+1)**2)
        if inner<=36:
            z = [math.sqrt(1-r*r*n/36) for n in (min(outer,36),inner)]
            result.append(((r*i/6,r*(i+1)/6),(r*j/6,r*(j+1)/6),tuple(z)))
    return result


def basis(view):
    zen,phi = np.deg2rad(view)
    w = np.array([np.sin(zen)*np.cos(phi),np.sin(zen)*np.sin(phi),np.cos(zen)])
    y = np.cross([0.,0.,1.],w)
    y /= np.linalg.norm(y)
    return np.column_stack([np.cross(y,w),y,w])


def ring(g):
    a = math.radians(.99*float(g))
    return [(0.,0.,1.)]+[(math.sin(a)*math.cos(t),math.sin(a)*math.sin(t),math.cos(a))
                         for t in np.arange(16)*np.pi/8 if g]


def projection(view,ray):
    w = basis(view)@ray
    assert abs(np.linalg.norm(w)-1.)<2.e-14
    src = np.array([.5,0.,np.sqrt(.75)])
    half = (w+src)/np.linalg.norm(w+src)
    return w[2],half[2]**2,(1-w@half)**5


def float_bounds(view,box):
    # Evaluate extrema of individual linear coordinates at the box corners.
    rays = np.array(list(product(*box)))@basis(view).T
    low,high = rays.min(axis=0),rays.max(axis=0)
    src = np.array([.5,0.,np.sqrt(.75)])
    return [(w[2],(w[2]+src[2])**2/(2+2*(other@src)),(1-np.sqrt((1+other@src)/2))**5)
            for w,other in ((low,high),(high,low))]


def inside(intervals,point):
    for (lo,hi),x in zip(intervals,point):
        assert lo/cone.S-5.e-15<=x<=hi/cone.S+5.e-15


def check_samples(g):
    # One nearest-to-centre point per cell plus four radial rings and the rim.
    exact = list(cone.cells(g))
    grid = boxes(g)
    assert len(grid)==len(exact)==(132 if g else 1)
    for view in (cone.A,cone.B):
        protected = [cone.projection(view,b) for b in exact]
        for i,(x,y,z) in enumerate(grid):
            a,b = (min(pair,key=abs) for pair in (x,y))
            point = (a,b,math.sqrt(1-a*a-b*b))
            inside(exact[i],point)
            inside(protected[i],projection(view,point))
            expected = np.array(float_bounds(view,grid[i])).T
            assert np.allclose(np.array(protected[i],dtype=float)/float(cone.S),expected,
                               rtol=0.,atol=5.e-15)
        radius = math.sin(math.radians(g))
        for frac,t in product((.125,.375,.625,.875,1.),np.arange(160)*np.pi/80):
            x,y = radius*frac*np.cos(t),radius*frac*np.sin(t)
            point = (x,y,np.sqrt(1-x*x-y*y))
            value = projection(view,point)
            matches = [i for i,(u,v,_) in enumerate(grid)
                       if u[0]-1.e-16<=x<=u[1]+1.e-16 and v[0]-1.e-16<=y<=v[1]+1.e-16]
            assert matches
            for idx in matches:
                inside(exact[idx],point)
                inside(protected[idx],value)
        chosen = list(cone.rays(g))
        assert len(chosen)==len(ring(g))
        for ray,box in zip(ring(g),chosen):
            assert ray[2]>=math.cos(math.radians(g))
            inside(box,ray)
            inside(cone.projection(view,box),projection(view,ray))


def check_integer():
    count = 0
    with localcontext() as ctx:
        ctx.prec = 80
        for g,view in product(cone.RADII,(cone.A,cone.B)):
            for w in list(cone.cells(g))+list(cone.rays(g)):
                v,h,_ = cone.projection(view,w)
                for k,high in product((0,1,63,1234,2047,2048),(False,True)):
                    a = D(k)/cone.N
                    x,m = D(v[high])/cone.S,D(h[not high])/cone.S
                    true = (1-m+a*m)**2*(x+(x*x+a*(1-x*x)).sqrt())
                    approx = D(cone.denominator(k,v[high],h[not high],high))/cone.S**3
                    err = (approx-true)*(1 if high else -1)
                    assert D('-1e-70')<=err<=D('1e-36')
                    count += 1
    assert count==7200


def numeric(g,upper):
    width = np.linspace(0.,1.,2049)[:,None]
    def values(view,side):
        if upper:
            bounds = np.array([float_bounds(view,w) for w in boxes(g)])
            v,h = bounds[:,side,0],bounds[:,1-side,1]
        else:
            v,h,_ = np.array([projection(view,w) for w in ring(g)]).T
        return (1-(1-width)*h)**2*v*(1+np.sqrt(1+width*(1/v**2-1)))
    a,b = values(cone.A,0),values(cone.B,1)
    if upper:
        a,b = a[:-1],b[1:]
    ratio = b.max(axis=1)/a.min(axis=1)
    return max(1.,ratio.max()),a,b


def check_bounds(g,result):
    lo,hi,witness,cell = result
    assert 1<=lo<=hi
    for upper,value,index in ((False,lo,witness),(True,hi,cell)):
        expected,a,b = numeric(g,upper)
        assert abs(expected-float(value))<=1.e-9
        if index is None:
            assert value==1
        else:
            k,i,j = index
            assert abs(b[k,j]/a[k,i]-float(value))<=1.e-9
            if not upper:
                # Independent direct lobe ratio at the chosen width and rays.
                first = projection(cone.A,ring(g)[i])
                second = projection(cone.B,ring(g)[j])
                def response(row):
                    v,h,_ = row
                    width = k/2048
                    masking = 2/(1+math.sqrt(1+width*(1-v*v)/v**2))
                    return masking/(v*h**2*(width+(1-h)/h)**2)
                assert abs(response(first)/response(second)-float(lo))<=1.e-9


def geometry():
    verify_trig()
    check_integer()
    results = {}
    for g in cone.RADII:
        check_samples(g)
        results[g] = cone.bracket(g)
        check_bounds(g,results[g])
    return results


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    for g,(lo,hi,w,c) in geometry().items():
        print(g,float(lo),float(hi),w,c)
