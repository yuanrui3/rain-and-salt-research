"""Independent checks for the two-pass timing and the reported sensitivity table."""
from fractions import Fraction as Q
from math import atan, degrees, fsum, isclose, pi, cos, sin
from pathlib import Path
from wheel_scan import lag, response

ROOT = Path(__file__).parent


def check(text):
    # 35.04 mm corresponds to exactly 876/25 in the printed summary.
    length = Q(876,25)
    advance = Q(16)*2*pi/(14*Q(1,5))
    separation = 10*advance-10*float(length)
    phase = 360*((10*advance/float(length))%1)
    for token in (f'{advance:.6f} mm',f'{separation:.3f} mm',f'{phase:.2f}°'):
        assert text.count(token)==1
    for h in (Q(0),Q(1,2),Q(1),length/15,length/12):
        # Fit the two real quadratures of the discrete centred window.
        angles = [float(2*k*h/length)*pi for k in range(-7,8)]
        scale = fsum(cos(a) for a in angles)/15
        assert abs(fsum(sin(a) for a in angles))<1e-14
        if h:
            assert isclose(scale,response(15,float(h),float(length)),abs_tol=1e-14)
        if abs(scale)<1e-14:
            scale = 0.
        name = f'{float(h):.3f}' if h else 'Unfiltered limit'
        value = f'{scale:.3f}'.replace('-','−')
        tilt = degrees(atan(abs(scale)*pi*2/float(length)))
        assert text.count(f'| {name} | {value} | {tilt:.2f}° |')==1
    for h in (0,10,20):
        assert response(15,h,10)==1.
    for args in ((0,1,1),(4,1,1),(3,-1,1),(3,1,0)):
        try:
            response(*args)
        except ValueError:
            continue
        raise AssertionError('invalid box filter')
    for v,s in ((16,16),(16,32),(16,8)):
        for x in range(801):
            # Separate trajectory crossings, with different time origins.
            release = Q(15)+Q(x,v)
            measured = Q(105)+Q(x,s)
            assert lag(x,90,v,s)==float(measured-release)


if __name__=='__main__':
    doc = (ROOT/'WheelScan.md').read_text()
    check(doc)
    for token in ['35.903916','8.639','88.76°','−0.182','7.41°']:
        try:
            check(doc.replace(token,'?'))
        except AssertionError:
            continue
        raise AssertionError('accepted an altered claim')
    print('PASS signs, tilt table, 2403 crossing times and five altered claims')
