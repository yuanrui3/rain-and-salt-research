"""Independent checks for opposite-view sensitivity. No experimental data."""
from math import atan,cos,fsum,pi,radians,sin,tan
from random import Random
from pathlib import Path
from angular import plane,variation,rows


def rectangles(theta,alpha,n=8192):
    # For fixed opening the positive excess at azimuth beta decreases on [0,pi/2].
    def f(i):
        beta = i*pi/(2*n)
        ray = atan(1/(1/tan(alpha)+2*tan(theta)*cos(beta)))
        return 1-(sin(ray/2)/sin(alpha/2))**2
    interior = fsum(f(i) for i in range(1,n))
    return (interior+f(n))/n,(interior+f(0))/n


def test():
    page = Path(__file__).with_name('Angular.md').read_text()
    for deg,area,solid in rows():
        assert page.count(f'| {deg}° | {area:.4f} | {solid:.4f} | 0 |')==1
        lo,hi = rectangles(radians(deg),radians(12.5))
        assert lo-1e-12<=solid<=hi+1e-12
        assert (deg==0 and area==solid==0) or (deg>0 and solid>area)
    rng = Random(905)
    for _ in range(64):
        tilt = rng.uniform(0,55)
        theta = radians(tilt)
        alpha = radians(rng.uniform(.5,min(60,70-tilt)))
        v = variation(theta,alpha)
        assert 0<=v<1 and abs(plane(theta,alpha,rng.uniform(1,100))-v)<1e-10
        lo,hi = rectangles(theta,alpha,256)
        assert lo<=v<=hi
        assert 0<=variation(theta,alpha/2)<=v
    for theta,alpha in ((-1,1),(0,0),(0,radians(61)),(radians(60),radians(31))):
        try:
            variation(theta,alpha)
        except ValueError:
            continue
        raise AssertionError('accepted invalid angle')
    assert rectangles(radians(50),radians(.98))[1]<.05
    assert rectangles(radians(50),radians(1))[0]>.05
    print('PASS solid-angle checks, monotone rectangles and 64 oblique configurations')


if __name__=='__main__':
    test()
