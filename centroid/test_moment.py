"""Pointwise planes and exact synthetic checks for a tangent centroid constraint."""
from fractions import Fraction as F
from itertools import product
from math import isqrt

S = 10**39
CAPS = (F(0), F(1, 10), F(1))


def secant(axes, radius):
    """Signed fixed-point slope from the +x, +y, -x and -y ring responses."""
    if radius <= 0:
        raise ValueError('positive radius required')
    return tuple((axes[i]-axes[i+2])*S//(2*radius) for i in range(2))


def plane(values, boxes, slope, upper):
    """Each value bounds h in units of S. Return the intercept in units of S²."""
    pick = min if upper else max
    best = max if upper else min
    a, b = slope
    return best(v*S-pick(a*x[0], a*x[1])-pick(b*y[0], b*y[1])
                for v, (x, y) in zip(values, boxes, strict=True))


def bound(intercept, slope, radius, cap, upper):
    """Restore the moment term using an upper bound on the Euclidean norm."""
    if radius < 0 or not 0 <= cap <= 1:
        raise ValueError('invalid centroid limit')
    d = sum(x*x for x in slope)
    norm = 1+isqrt(d-1) if d else 0
    penalty = radius*norm*cap.numerator
    scale = cap.denominator
    if upper:
        return -((-intercept*scale-penalty)//(scale*S))
    return (intercept*scale-penalty)//(scale*S)


def check():
    points = ((3, 0), (0, 3), (-3, -3), (0, 0))
    assert all((-x,-y) not in points for x,y in points[:3])
    assert tuple(map(sum, zip(*points[:3]))) == (0, 0)
    boxes = [((x*S, x*S), (y*S, y*S)) for x,y in points]
    slopes = ((0, 0), (3*S, -4*S), (-2*S, S), (S//3, -S//7))
    for a,b in slopes:
        ring = (a*2, b*2, -a*2, -b*2)
        assert secant(ring, 2*S) == (a, b)
        heights = [17*S+a*x+b*y for x,y in points]
        for upper in (True, False):
            offset = plane(heights, boxes, (a,b), upper)
            assert offset == 17*S*S
            assert bound(offset, (a,b), 5*S, F(0), upper) == 17*S
            if (a,b) == (3*S,-4*S):
                assert bound(offset, (a,b), 5*S, F(1,10), upper) == (39 if upper else 29)*S//2
            rectangle = [((-2*S, 3*S), (-4*S, S))]
            expected = (max if upper else min)(9*S-a*x-b*y
                       for x,y in product((-2,3), (-4,1)))
            assert plane([9*S], rectangle, (a,b), upper) == expected*S

    count = 0
    for weights in product(range(11), repeat=4):
        if sum(weights) != 10:
            continue
        moment = [sum(w*x for x,w in zip(axis, weights)) for axis in zip(*points)]
        for cap in CAPS:
            if sum(x*x for x in moment) > (50*cap)**2:
                continue
            for heights in ((1, 2, 3, 4), (9, -2, 4, 4), (1, 1, 1, 1)):
                values = [S*v for v in heights]
                truth = F(sum(w*v for w,v in zip(weights, values)), 10)
                for b in slopes:
                    lo, hi = [bound(plane(values, boxes, b, upper), b, 5*S, cap, upper)
                              for upper in (False, True)]
                    assert lo <= truth <= hi
                    count += 1
    print('PASS asymmetric zero centroid, secants, rectangles and', count, 'enclosures')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
