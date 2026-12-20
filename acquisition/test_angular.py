"""Check the angular construction by direct integration on shifted grids."""
from math import cos, fsum, pi
from angular import STATES, audit, bounds


def illumination(a,x):
    return 1+.25*cos(x)+float(a)*cos(4*x)


def lobe(b,x):
    return 1+.5*cos(x)+float(b)*cos(4*x)


def circle(a,b,theta,n):
    return fsum(illumination(a,j*2*pi/n)*lobe(b,theta-j*2*pi/n)
                for j in range(n))/n


def sector(a,x,width,n=512):
    return fsum(illumination(a,x+width*((j+.5)/n-.5)) for j in range(n))/n


def check():
    changes = audit()
    for key,states in STATES.items():
        for t,(a,b) in enumerate(states):
            values = [lobe(b,j*pi/1024) for j in range(1025)]
            assert min(values)>0 and all(x>y for x,y in zip(values,values[1:]))
            assert min(illumination(a,j*pi/1024) for j in range(2048))>=-1e-14
            for x in (0.,.29,.74,pi,5.24):
                assert abs(sector(a,x,pi/2)-sector(0,x,pi/2))<1e-14
            assert abs(sector(a,0,pi/4)-sector(0,0,pi/4))>.1
            for j in range(31):
                theta = (j+.37)*2*pi/31
                expected = 1+cos(theta)/16+(2+t)*cos(4*theta)/512
                for n in (17,64):
                    assert abs(circle(a,b,theta,n)-expected)<1e-14
        raw = [circle(.5,b,0,97) for a,b in states]
        assert abs(raw[1]-raw[0]-float(changes[key]))<1e-14
    for bad in ((0,1,1),(1,0,1),(1,2,1)):
        try:
            bounds(*bad)
        except ValueError:
            continue
        raise AssertionError('invalid ratio accepted')
    print('Four explanations, shifted probes, angle sweeps and finer-light controls passed')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
