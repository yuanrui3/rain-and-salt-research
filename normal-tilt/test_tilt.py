"""Geometry controls on invented views, independent of the measured pair."""
from math import cos, sin, sqrt, radians, fsum
from fractions import Fraction as F

from tilt import ri, paired


def direct(normal,view):
    x,y,z = normal
    theta,az = map(radians,view)
    ray = sin(theta)*cos(az),sin(theta)*sin(az),cos(theta)
    light = .5,0,sqrt(3)/2
    h = [a+b for a,b in zip(light,ray)]
    return (fsum(a*b for a,b in zip(normal,ray)),
            fsum(a*b for a,b in zip(h,normal))**2/fsum(a*a for a in h))


def projections():
    views = ((38,15),(65,80))
    mirrored = tuple((t,-az) for t,az in views)
    count = 0
    for n in ri.rays(3):
        source = [sum(z)/(2*ri.S) for z in n]
        expected = tuple(x for view in views for x in direct(source,view))
        boxes = paired(n,views)
        other = paired((n[0],ri.neg(n[1]),n[2]),mirrored)
        for (a,b),(c,d),value in zip(boxes,other,expected,strict=True):
            assert a/ri.S-1e-14 <= value <= b/ri.S+1e-14
            assert max(a,c) <= min(b,d)
        count += 1
    return count


def shared():
    views = ((40,0),(65,70))
    samples = [paired(n,views) for n in ri.rays(4)]
    values = []
    for v,h,w,k in samples:
        # Width one gives P = 1+v. Keep exact interval sides.
        values.append((ri.S+w[1],ri.S+v[0]))
    coherent = max(F(b,a) for b,a in values)
    unrelated = F(max(b for b,a in values),min(a for b,a in values))
    assert unrelated > coherent
    try:
        paired(next(ri.rays(0)),views[::-1])
    except AssertionError:
        return
    raise AssertionError('reversed Fresnel order accepted')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    shared()
    print(projections(),'synthetic orientation and mirror checks passed')
