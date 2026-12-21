"""Check spatial derivatives without using the implementation's formulas."""
from math import exp, log, atan2, pi, hypot, sin, cos
from sheet import inverse, evaluate, power, exponential, SITES, compare


def close(x, y, eps=1e-9):
    assert abs(x-y) <= eps, (x,y)


def controls():
    def linear(t, c, k):
        return lambda r: (t+c*(r-7), k*(r-7), c, k)
    for shift, rate, rise in ((0,0,1), (.2,0,1), (0,-.3,1), (1,-.5,0), (0,2,-3)):
        r, move, jac, lift, s,a,b = evaluate(linear(shift,rate,rise), 10.)
        expected = 7+(3-shift)/(1+rate)
        close(r, expected, 1e-12)
        close(lift, (expected-10)*rise)
        close(move, 10-expected)
        close(jac, 1+rate)
        close(s, atan2(abs(rise), 1+rate)*180/pi)
        close(a,b)
    for case,x in ((linear(0,-1,1),7.), (linear(7,-2,1),10.),
                   (linear(.5,0,1),7.4), (linear(-1,0,1),13.5),
                   (linear(-1,0,1),6.1), (linear(1,0,1),14.2),
                   (linear(0,0,1),float('nan'))):
        try:
            inverse(case,x)
        except ValueError:
            continue
        raise AssertionError('invalid query accepted')
    assert [compare(d,1.) for d in (1-2e-9, 1+5e-10, 1+2e-9)] == ['fit','tie','transport']


def displacement(f, r):
    if f is power:
        return .66*exp(4.04*log(5.5/r)), .26*exp(3.25*log(5.5/r))
    return .54*exp((5.5-r)/2.035), .25*exp((5.5-r)/2.31)


def test(f,x,h):
    r = x
    for _ in range(60):
        r = x-displacement(f,r)[0]
    result = evaluate(f,x)
    close(r, result[0], 1e-12)
    close(x-r, result[1], 1e-12)
    close(displacement(f,r)[1]-displacement(f,x)[1], result[3], 1e-12)
    # Require convergence at two finer baseline lengths.
    u0,z0 = displacement(f,r-h)
    u1,z1 = displacement(f,r+h)
    dx = 2*h+u1-u0
    dz = z1-z0
    close(dx/(2*h), result[2])
    close(dz/dx, f(r)[3]/(1+f(r)[2]))
    close(atan2(abs(dz), dx)*180/pi, result[4])
    close(atan2(abs(dz), 2*h)*180/pi, result[5])
    change = displacement(f,x+h)[1]-displacement(f,x-h)[1]
    close(atan2(abs(change), 2*h)*180/pi, result[6])
    phi = .93
    # Azimuthal tangent (-x sin phi, x cos phi, 0) and radial secant.
    a,b,c = dx*cos(phi), dx*sin(phi), dz
    d,e = -x*sin(phi), x*cos(phi)
    nx,ny,nz = -c*e, c*d, a*e-b*d
    length = hypot(nx,ny,nz)
    angle = result[4]*pi/180
    close(nx/length, sin(angle)*cos(phi))
    close(ny/length, sin(angle)*sin(phi))
    close(nz/length, cos(angle))
    close(a*nx+b*ny+c*nz, 0.)
    close(d*nx+e*ny, 0.)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    for model in (power, exponential):
        for site in SITES:
            for step in (.000025, .0000125):
                test(model,site,step)
    print('PASS 5 linear controls, 7 invalid queries, 16 inverse and tangent checks')
