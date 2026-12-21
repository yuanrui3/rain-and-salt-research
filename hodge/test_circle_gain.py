"""Independent trigonometric checks for the cap on relative tightening."""
from math import sqrt,pi,sin,cos,dist,asin,hypot,fsum
import numpy as np
from error_circle import circle

K = np.array([0.,0.,1.])


def unit(a,b):
    return np.array([sin(a)*cos(b),sin(a)*sin(b),cos(a)])


def check(a,u,m,n):
    r = dist(m,n)
    e = u-K
    length = hypot(*e)
    above = 2*r*length-length**2
    _,highest,_ = circle(e,m,r)
    if not r or not length:
        assert abs(above-highest)<1e-15
        return 0.
    cosine = fsum(x*y for x,y in zip(e,m))/length
    beta = asin(max(-1.,min(1.,cosine)))
    eta = asin(r/2)
    value = (above-highest)/(2*r*length)
    assert -1e-11<=value<=1-cos(2.5*a)+1e-11
    assert abs(value-(1-cos(beta-eta)))<1e-10
    return value


def run():
    _,high,z = circle((.6,0.,-.2),K,1/3)
    assert abs(z-17/18)<1e-15 and abs(high+19/45-sqrt(35)/15)<1e-15
    assert f'{high:.5f}'=='-0.02782' and f'{-.4+2*sqrt(.4)/3:.5f}'=='0.02164'
    assert f'{100*(1-cos(2.5*pi/36)):.2f}'=='2.37'
    rng = np.random.default_rng(8)
    for a in (pi/1800,pi/36,pi/9,pi/4,pi/3):
        x,y = unit(a,0),unit(a,pi)
        assert abs(check(a,x,y,x)-(1-cos(2.5*a)))<1e-10
        check(a,K,x,y)
        check(a,x,y,y)
        for _ in range(100):
            check(a,*[unit(rng.uniform(.2*a,a),rng.uniform(0,2*pi)) for _ in range(3)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS sign switch, 500 cap samples, five sharp cases and degenerate inputs')
