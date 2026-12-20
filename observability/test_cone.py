"""Check the printed table against direct extreme-ray and area calculations."""
from math import cos,fsum,pi,radians,sin,sqrt,tan
from pathlib import Path
from cone import ellipse


def test():
    text = Path(__file__).with_name('Cone.md').read_text()
    alpha = radians(12.5)
    for degrees in range(0,51,10):
        angle = radians(degrees)
        reach = 10*sin(alpha)/cos(angle+alpha)
        x,a,_,tv = ellipse(10,angle,alpha)
        assert abs(reach-(x+a))<1e-12
        k = tan(alpha)*tan(angle)
        n = 10000
        # Area of the central strip [-k,k] in a unit disk.
        mass = 4*k/(pi*n)*fsum(sqrt(1-((i+.5)*k/n)**2) for i in range(n))
        assert abs(mass-tv)<1e-10
        row = f'| {degrees}° | {reach:.2f} | {reach/cos(angle):.2f} | {mass:.4f} |'
        assert text.count(row)==1
    print('PASS six rows, extreme rays and disk integrals')


if __name__=='__main__':
    test()
