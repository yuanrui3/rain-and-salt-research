"""Only constructed directions."""
from math import atan, sqrt, sin, cos
from normal_cells import quantize, measure

assert quantize(0,'A')==128 and quantize(0,'B')==0
assert quantize(-.5,'B')==-64 and quantize(.5,'B')==64
pole = (0,0,1)
assert abs(measure([pole],'A')[2]-atan(sqrt(2)/255))<1e-14
assert measure([pole],'B')==(1,0,0,0,0)
def ray(angle):
    return sin(angle),0,cos(angle)
for mode in ('A','B'):
    n,pairs,error,hidden,_ = measure([pole,ray(.001),ray(.002),ray(.2)],mode)
    assert (n,pairs)==(2,3) and abs(hidden-.002)<1e-14
assert measure([ray(-.001),ray(.001)],'A')[:2]==(2,0)
assert measure([ray(-.001),ray(.001)],'B')[:2]==(1,1)
print('Pole, signed ties, within-code diameter and sign-crossing checks passed.')
for mode in ('A','B'):
    for bad in ([(0,0,0)], [(1.1,0,0)], [(0,float('nan'),0)], []):
        try:
            measure(bad,mode)
        except ValueError:
            continue
        raise AssertionError('Invalid input accepted')
