"""A closed normal path, computed by rational transport and an explicit frame."""
from fractions import Fraction as F
from math import atan2, cos, dist, hypot, isclose, pi, sin, sqrt, tan


def check_codes():
    # Circular codes. Compare nearest-angle indexing with a brute-force
    # search including wraparound and points halfway between codewords.
    for bits in range(9):
        n = 2**bits
        code = [(cos(2*pi*j/n), sin(2*pi*j/n)) for j in range(n)]
        bound = 2*sin(pi/(2*n))
        largest = 0.
        for j in range(-4*n, 4*n+1):
            angle = 2*pi*j/(8*n)
            u = cos(angle), sin(angle)
            error = dist(u, code[round(j/8) % n])
            nearest = min(dist(u, v) for v in code)
            assert abs(error-nearest) < 2e-15
            largest = max(largest, error)
        assert abs(largest-bound) < 2e-15
    print('PASS uniform circular codes from zero through eight bits')


def dot(u, v):
    return sum(a*b for a, b in zip(u, v, strict=True))


def cross(u, v):
    a, b, c = u
    d, e, f = v
    return b*f-c*e, c*d-a*f, a*e-b*d


def linear(a, x, b, y):
    return tuple(a*u+b*v for u, v in zip(x, y, strict=True))


def walk(path, v):
    for p, q in zip(path, path[1:]):
        assert dot(p, p) == dot(q, q) == 1 and dot(p, v) == 0
        s = -F(dot(v, q), 1)/(1+dot(p, q))
        w = linear(1, v, s, linear(1, p, 1, q))
        assert dot(w, q) == 0 and dot(w, w) == dot(v, v)
        v = w
    return v


def frame(path, v):
    # Rebuild an orthonormal basis for each leg. Keep both coefficients.
    for p, q in zip(path, path[1:]):
        if p == q:
            continue
        k = cross(p, q)
        axis = tuple(float(x)/hypot(*k) for x in k)
        v = linear(dot(v, axis), axis, dot(v, cross(axis, p)), cross(axis, q))
    return v


def check_reachability():
    z = (0., 0., 1.)
    for j in range(-512, 513):
        angle = pi*j/512
        t = sqrt(tan(abs(angle)/6))
        a, b = 2*t/(1+t*t), (1-t*t)/(1+t*t)
        assert b > 0
        path = (z,)+((a, 0., b), (0., a, b), z)*3
        result = frame(path if j >= 0 else path[::-1], (1., 0., 0.))
        assert dist(result, (cos(angle), sin(angle), 0.)) < 1e-14
    print('PASS 1025 nine-step paths with prescribed final direction')


def check_small_tilt():
    z = (0., 0., 1.)
    beta = pi/18
    h = 40*atan2(tan(beta/2)**2, 1)
    assert round(h*180/pi, 3) == 17.542
    for sign in (-1, 1):
        loop = (z,)+((sin(beta), 0., cos(beta)), (0., sin(beta), cos(beta)), z)*20
        out = frame(loop if sign > 0 else loop[::-1], (1., 0., 0.))
        assert dist(out, (cos(h), sign*sin(h), 0.)) < 1e-14
    for span, bits in ((h, 5), (pi, 9)):
        for k in (bits-1, bits):
            count = 2**k
            centres = [-span+(2*i+1)*span/count for i in range(count)]
            errors = []
            for i in range(count+1):
                t = -span+2*i*span/count
                errors.append(min(hypot(cos(t)-cos(v), sin(t)-sin(v)) for v in centres))
            assert abs(max(errors)-2*sin(span/(2*count))) < 2e-15
            assert (max(errors) < .01) == (k == bits)
    print('PASS twenty loops at ten degrees and five versus nine bit thresholds')


def test():
    z, x, y = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    count = 0
    for den in (3, 9, 99, 999):
        t = F(1, den)
        a, b = 2*t/(1+t*t), (1-t*t)/(1+t*t)
        p, q = (a, 0, b), (0, a, b)
        c, s = (1-t**4)/(1+t**4), 2*t*t/(1+t**4)
        if den == 3:
            assert (a, b, c, s) == (F(3, 5), F(4, 5), F(40, 41), F(9, 41))
        loop = (z, p, q, z)
        if den == 3:
            assert walk(loop[:3], x) == (F(40, 41), F(36, 205), F(-27, 205))
        for v in (x, y, (F(-5, 13), F(12, 13), 0), (0, 0, 0)):
            final = walk(loop, v)
            assert final == linear(c, v, s, cross(z, v))
            assert walk(loop[::-1], final) == v
            assert walk((z, p, z), v) == walk((z, z), v) == v
            assert dist(frame(loop, v), final) < 1e-14
            midpoint = linear(F(1, 2), final, F(1, 2), v)
            radius = hypot(*v)*float(t*t)/sqrt(1+float(t**4))
            for target in (v, final):
                assert isclose(dist(target, midpoint), radius, abs_tol=1e-15)
            count += 1

    angle = 2*atan2(1, 9)
    # The same transported opening of 0.1 rad defines two unit normals.
    for direction in (x, (F(40, 41), F(9, 41), 0)):
        plus, minus = [linear(cos(.05), z, sign*sin(.05), direction) for sign in (1, -1)]
        assert isclose(hypot(*plus), 1.) and isclose(hypot(*minus), 1.)
        assert isclose(atan2(hypot(*cross(plus, minus)), dot(plus, minus)), .1)
    assert isclose(cos(angle), 40/41) and isclose(sin(angle), 9/41)
    print('PASS', count, 'exact loops, reverse paths, retracing, independent frames and radius')


if __name__ == '__main__':
    test()
    check_reachability()
    check_codes()
    check_small_tilt()
