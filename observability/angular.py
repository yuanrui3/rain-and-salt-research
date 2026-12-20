"""Opposite oblique probes with uniform sensitivity per unit solid angle."""
from math import asin,cos,fsum,hypot,pi,radians,sin,sqrt,tan
from cone import ellipse


def integral(f,left,right,n=512):
    # Composite Simpson over 2n equal panels.
    h = (right-left)/(2*n)
    return h/3*(f(left)+f(right)+fsum((2 if j%2==0 else 4)*f(left+j*h)
                                     for j in range(1,2*n)))


def mass(t):
    # Stable evaluation of 1-cos(atan(t)).
    s = hypot(1,t)
    return (t/s)*(t/(s+1))


def variation(theta,alpha):
    if not (0<=theta and 0<alpha<=pi/3 and theta+alpha<pi/2):
        raise ValueError('outside the stated tilt and opening domain')
    t = tan(alpha)
    def fraction(beta):
        threshold = t/(1+2*t*tan(theta)*cos(beta))
        return 1-mass(threshold)/mass(t)
    return 2/pi*integral(fraction,0,pi/2)


def plane(theta,alpha,d):
    # Integrate on x>=0 for each ellipse, under each viewing density.
    offset,a,b,_ = ellipse(d,theta,alpha)
    height = d*cos(theta)
    half_base = d*sin(theta)
    def portion(center,sensor):
        def strip(u):
            x = center+a*sin(u)
            y = b*cos(u)
            z = (x-sensor)**2+height**2
            return 2*height*y*a*cos(u)/(z*sqrt(z+y*y))
        return integral(strip,asin(-center/a),pi/2)/(2*pi*mass(tan(alpha)))
    positive = portion(offset,-half_base)
    negative = portion(-offset,half_base)
    common = portion(-offset,-half_base)
    assert abs(positive-.5)<1e-10 and abs(negative-.5)<1e-10
    # Right exclusive region plus right overlap. By reflection this is TV.
    return (positive-common)+(negative-common)


def rows():
    alpha = radians(12.5)
    for degrees in range(0,51,10):
        theta = radians(degrees)
        value = variation(theta,alpha)
        for d in (10,10/cos(theta)):
            assert abs(value-plane(theta,alpha,d))<1e-10
        yield degrees,ellipse(10,theta,alpha)[-1],value


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print('tilt_deg area_TV solid_angle_TV solid_angle_half_plane')
    for deg,area,solid in rows():
        print(deg,f'{area:.8f}',f'{solid:.8f}',0)
