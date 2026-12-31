"""Check the detector coordinate convention and all displayed bounds."""
from fractions import Fraction as F
from math import cos, sin, radians, sqrt
from pathlib import Path

from roll import cone, endpoints, partners


def cartesian(view,x,y,z):
    theta,phi = map(radians,view)
    # Rotate local coordinates around world Y, then around world Z.
    u = x*cos(theta)+z*sin(theta)
    return u*cos(phi)-y*sin(phi),u*sin(phi)+y*cos(phi),z*cos(theta)-x*sin(theta)


def check_frame(g):
    rays = list(cone.rays(g))
    other = partners(rays)
    a = radians(.99*float(g))
    for view in (cone.A,cone.B):
        axis = cartesian(view,0,0,1)
        for i,box in enumerate(rays):
            t = radians(22.5*(i-1))
            x,y,z = (cos(t)*sin(a),sin(t)*sin(a),cos(a)) if i else (0,0,1)
            ray = cartesian(view,x,y,z)
            dot = sum(v*w for v,w in zip(ray,axis))
            rotated = tuple(2*dot*v-w for v,w in zip(axis,ray))
            for w,target in ((ray,box),(rotated,rays[other[i]])):
                c = .5*w[0]+sqrt(.75)*w[2]
                values = w[2],(w[2]+sqrt(.75))**2/(2+2*c),(1-sqrt((1+c)/2))**5
                for v,(lo,hi) in zip(values,cone.projection(view,target)):
                    assert lo/cone.S-1e-14<=v<=hi/cone.S+1e-14


def check_text():
    lines = Path(__file__).with_name('Roll.md').read_text(encoding='utf-8').splitlines()
    table = {}
    for line in lines:
        if not line.startswith('| ') or '°' not in line:
            continue
        radius,angle,interval,*labels = map(str.strip,line.strip('|').split('|'))
        for turn in (['0°','180°'] if angle=='Either' else [angle]):
            key = F(radius[:-1]),{'0°':0,'180°':1}[turn]
            assert key not in table
            table[key] = interval,labels
    assert len(table)==6
    from study import readings
    from paired import BASE
    ratios = readings((BASE.parent/'cross-view'/'bounds.txt').read_text(encoding='ascii'))
    for g in cone.RADII:
        check_frame(g)
        low,high = endpoints(g,False),endpoints(g,True)
        for j in (0,1):
            interval,labels = table[g,j]
            digits = list(map(F,interval.split('–')))
            assert len(digits)==(2 if g else 1)
            assert digits[0]<=low[j]<digits[0]+F(1,10**6)
            assert digits[-1]-F(1,10**6)<high[j]<=digits[-1]
            expected = ['Excluded' if 21*high[j]<19*r else 'Fit' if 21*low[j]>19*r
                        else 'Open' for r in ratios.values()]
            assert expected==labels
    print('PASS both frame rotations, six ratio intervals and 18 classifications')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check_text()
