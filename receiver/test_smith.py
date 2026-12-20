"""Test the change of masking law without reselecting specimens or directions."""
from fractions import Fraction as F
from itertools import product
from math import cos, radians, sin, sqrt, tan
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def multiplier(x, y):
    return 1 + x*y/(1+x+y)


def algebra():
    grid = [F(n, 9) for n in range(19)]
    for x, a, b in product(grid, repeat=3):
        assert (multiplier(x, b)-multiplier(x, a))*(1+x+a)*(1+x+b) == x*(1+x)*(b-a)
        if a <= b:
            assert multiplier(x, a) <= multiplier(x, b)


def smith(width, theta):
    def lam(degrees):
        return (sqrt(1+(width*tan(radians(degrees)))**2)-1)/2
    return multiplier(lam(30), lam(theta))


def visibility(width, theta):
    # Direct visibility G/(4 cos(light) cos(view)) in projected coordinates.
    u, v = cos(radians(30)), cos(radians(theta))
    def projected(t):
        return sqrt(t*t + width*width*(1-t*t))
    a, b = projected(u), projected(v)
    return 1/((u+a)*(v+b)), 1/(2*(v*a+u*b))


def cone_checks():
    radius = F(41, 20)
    assert 45+radius < 70-radius
    tilt = (70-45-2*radius)/2
    assert tilt == F(1045, 100) and 45+radius+tilt == 70-radius-tilt
    for width in (1e-5, 0.07, 0.31, 0.5, 1.0):
        totals = []
        for centre, weights in ((45, [3, 2, 5, 8, 1]), (70, [6, 9, 2, 3, 4])):
            separate = height = 0
            for offset, weight in zip((-1, -0.25, 0, 0.5, 1), weights, strict=True):
                theta = centre+float(radius)*offset
                s, h = visibility(width, theta)
                assert abs(h/s-smith(width, theta)) < 1e-14
                # Nonnegative, deliberately different ray intensities.
                scale = weight*(1+offset**2+theta/30)/sum(weights)
                separate += scale*s
                height += scale*h
            totals.append((separate, height))
        (sa, ha), (sb, hb) = totals
        assert ha*sb <= sa*hb + 1e-13
    # The ordering assumption matters if the two views are exchanged.
    assert smith(1, 70) > smith(1, 45)


def vector_checks():
    """Independent 3D evaluations of the two published witness geometries."""
    import numpy as np

    def ray(zenith, azimuth, offset=0, bearing=0):
        t, p, d, b = map(radians, (zenith, azimuth, offset, bearing))
        v = np.array([sin(t)*cos(p), sin(t)*sin(p), cos(t)])
        east = np.array([-sin(p), cos(p), 0.])
        w = v*cos(d) + (cos(b)*np.cross(east, v) + sin(b)*east)*sin(d)
        assert abs(w@w-1) < 1e-14
        return w

    light = ray(30, 0)

    def lobe(n, v, a):
        # Fresnel one. Cancel the common squared width before its limit.
        h = (light+v)/np.linalg.norm(light+v)
        u, w = light@n, v@n
        assert min(u, w) > 0
        d = 1/(1-(1-a)*(n@h)**2)**2
        return d/(2*(u*sqrt(a+(1-a)*w*w) + w*sqrt(a+(1-a)*u*u)))

    normal = ray(0, 0)
    first, second = ray(45, 0, .99*2.05, 180), ray(70, 60, .99*2.05, 225)
    assert lobe(normal, first, 1/2048)/lobe(normal, second, 1/2048) > 1.05489
    tilted = ray(1.98, 0)
    assert lobe(tilted, ray(45, 0), 0)/lobe(tilted, ray(70, 60), 0) > 1.06259


def records():
    from check_results import verify
    from cone import N
    assert N == 2048
    positive = verify()
    assert positive > F('1.05494')
    lower_height = F('1.05494')/(1 + F(1, 12*N))
    assert lower_height > F('1.05489')

    def rows(name):
        return [line.split() for line in (ROOT/name).read_text().splitlines()[1:]]
    tilt, = [r for r in rows('normal-tilt/results.txt') if len(r) == 5 and r[0] == '2']
    assert tilt[3] == '1:0' and F(tilt[1]) > F('1.06259')
    fixed = [r for r in rows('cross-view/bounds.txt') if r[1] == '700']
    assert [r[0] for r in fixed] == ['S1', 'S2', 'S3']
    free, = [r for r in rows('receiver/results.txt')
             if r[0] == '41/20' and len(r) == 5]
    low, high = map(F, free[1:3])
    ceilings = []
    for folder, cols in (('centroid', 5), ('aperture-balance', 6)):
        record, = [r for r in rows(folder+'/results.txt')
                   if len(r) == cols and r[:2] == ['41/20', '0']]
        ceilings.append(F(record[3]))
    for _, _, _, lower, upper, *pair in fixed:
        assert pair == ['45', '0', '70', '60'] and lower == upper
        e = F(lower)
        assert e > F(64, 1000)
        ratio = (1+e)/(1-e)
        assert ratio*F(99, 101) > high
        assert 1 < ratio*F(95, 105) < low
        assert ratio*F(95, 105) > max(ceilings)
        assert ratio*F(95, 105) < min(F('1.05489'), F('1.06259'))
        assert ratio*F(99, 101) > F(tilt[2])


if __name__ == '__main__':
    algebra()
    cone_checks()
    vector_checks()
    records()
    print('PASS Smith ratio identity, projected visibility, three specimens and detector bounds')
