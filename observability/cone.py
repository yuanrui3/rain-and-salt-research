"""A cone aimed at the origin, intersecting an infinite flat sample plane."""
from math import asin,atan,cos,fsum,hypot,isfinite,pi,radians,sin,sqrt,tan


def ellipse(distance,theta,alpha):
    if not (isfinite(distance) and distance>0 and 0<=theta and 0<alpha and theta+alpha<pi/2):
        raise ValueError('need a finite ellipse with axis aimed at the origin')
    c,s,t = cos(theta),sin(theta),tan(alpha)
    den = c*c-t*t*s*s
    center = distance*t*t*s/den
    a = distance*c*t/den
    b = distance*c*t/sqrt(den)
    k = t*tan(theta)
    tv = 2*(asin(k)+k*sqrt(1-k*k))/pi
    return center,a,b,tv


def ray_polygon(d,theta,alpha,n):
    # Apex at (-d sin(theta), 0, d cos(theta)). Intersect boundary rays with z=0.
    s,c = sin(theta),cos(theta)
    sa,ca = sin(alpha),cos(alpha)
    for i in range(n):
        u = 2*pi*i/n
        dx,dy,dz = ca*s+sa*c*cos(u),sa*sin(u),-ca*c+sa*s*cos(u)
        travel = -d*c/dz
        assert travel>0
        yield (-d*s+travel*dx,travel*dy)


def area(points):
    return fsum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1],strict=True))/2


def right_half(poly):
    # Clip the projected footprint against x>=0.
    for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1],strict=True):
        if x>=0:
            yield x,y
        if x*u<0:
            yield 0.,y-x*(v-y)/(u-x)


def check(d,theta,alpha):
    center,a,b,tv = ellipse(d,theta,alpha)
    poly = list(ray_polygon(d,theta,alpha,8192))
    assert max(abs(((x-center)/a)**2+(y/b)**2-1) for x,y in poly)<1e-12
    assert abs(max(hypot(x,y) for x,y in poly)-(center+a))<1e-12
    mass = area(poly)
    assert abs(mass/(pi*a*b)-1)<5e-7
    # Measure a half-plane contrast directly on the two opposite footprints.
    opposite = [(-x,-y) for x,y in poly]
    diff = (area(list(right_half(poly)))-area(list(right_half(opposite))))/mass
    assert abs(tv-diff)<5e-7
    return center,a,b,tv


def main():
    alpha = radians(12.5)
    print('nadir diameter cm',f'{20*tan(alpha):.6f}')
    print('full angle at 10 cm deg',f'{360*atan(.44)/pi:.6f}')
    print('distance at 25 degrees cm',f'{4.4/tan(alpha):.6f}')
    print('degrees fixed_range_radius_cm fixed_height_radius_cm opposite_TV_unclipped')
    for degrees in range(0,51,10):
        theta = radians(degrees)
        x,a,b,tv = check(10,theta,alpha)
        u,p,q,other = check(10/cos(theta),theta,alpha)
        assert abs(tv-other)<1e-12
        print(degrees,f'{x+a:.6f}',f'{u+p:.6f}',f'{tv:.6f}')
    for args in ((0,0,alpha),(10,-1,alpha),(10,0,0),(10,pi/2-alpha,alpha)):
        try:
            ellipse(*args)
        except ValueError:
            continue
        raise AssertionError('accepted invalid cone')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    main()
