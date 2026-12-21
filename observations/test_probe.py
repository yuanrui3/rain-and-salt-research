"""Independent polytope test using only the speed bounds at consecutive knots."""
from fractions import Fraction as F
from itertools import combinations

from probe import first, halfway


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def vertices(a, column, lo, hi):
    # Coordinates h, p, q. Obtain every plane from the four segment
    # durations and distances. Each affine row ends with its constant.
    durations = [(0, 0, 0, F(1, 4)), (1, 0, 0, F(-1, 4)),
                 (0, 0, 0, F(1, 4)), (-1, 0, 0, F(3, 4))]
    distances = [(0, 1, 0, 0), (0, -1, 0, F(1, 2)),
                 (0, 0, 1, 0), (0, 0, -1, F(1, 2))]
    planes = []
    for dt, dx in zip(durations, distances):
        for sign, speed in ((-1, a), (1, 2-a)):
            row = [sign*(x-speed*t) for t, x in zip(dt, dx)]
            planes.append((row[:3], -row[3]))
    axis = [int(i == column) for i in range(3)]
    planes += [(axis, hi), ([-x for x in axis], -lo)]
    for (r, i), (s, j), (t, k) in combinations(planes, 3):
        det = dot(r, cross(s, t))
        if not det:
            continue
        point = tuple(F(i*x+j*y+k*z, det)
                      for x, y, z in zip(cross(s, t), cross(t, r), cross(r, s)))
        if all(dot(row, point) <= rhs for row, rhs in planes):
            h, p, q = point
            assert F(1, 4) < h < F(3, 4)
            yield p-q


def noisy(a):
    quarter = F(1, 4)
    radius = (1-a)/4
    for error in (F(0), radius/3, radius, 2*radius):
        r = min(error, radius)
        # The endpoint query centred on the identity attains the worst width.
        low, high = first(a, quarter-error, quarter+error)
        assert (high-low)/2 == radius+r
        # For two inverse piecewise linear maps the extreme difference
        # occurs at a knot of either map or at a shared boundary.
        def inverse(x, p):
            if x <= p:
                return quarter*x/p
            return quarter+quarter*(x-p)/(2*quarter-p)
        p, q = quarter+r, quarter-r
        worst = max(abs(inverse(x, p)-inverse(x, q))
                    for x in (F(0), p, q, 2*quarter))
        assert worst == 2*r/(1+4*r) <= 2*error
        assert (p-a/4)-(q-(2-a)/4) == 2*(radius+r)


def main():
    a = F(1, 2)
    assert halfway(a, F(160, 480), F(180, 480)) == (0, F(1, 4))
    assert halfway(a, F(165, 480), F(175, 480)) == (F(1, 48), F(1, 4))
    count = 0
    for a in (F(1, 20), F(1, 3), F(1, 2), F(3, 4), F(19, 20)):
        noisy(a)
        endpoints = {F(i, 8) for i in range(9)}
        endpoints.update((a/4, (2-a)/4, (1+a)/4, (3-a)/4, 1/(2*(2-a))))
        spans = [(x, x) for x in endpoints]
        spans += [(x-F(1, 13), x+F(1, 19)) for x in endpoints]
        spans.append((F(0), F(1)))
        for column, query in enumerate((halfway, first)):
            for lo, hi in spans:
                candidates = list(vertices(a, column, lo, hi))
                expected = (min(candidates), max(candidates)) if candidates else None
                assert query(a, lo, hi) == expected
                count += 1
        assert halfway(a, F(1, 2), F(1, 2)) == (-(1-a)/2, (1-a)/2)
        for p in (a/4, F(1, 4), (2-a)/4):
            low, high = first(a, p, p)
            assert low <= 0 <= high and high-low == (1-a)/2
    for args in ((0, 0, 1), (1, 0, 1), (a, 1, 0), (.5, 0, 1)):
        try:
            halfway(*args)
        except ValueError:
            continue
        raise AssertionError(args)
    print('PASS', count, 'exact probe intervals against vertex enumeration')


if __name__ == '__main__':
    main()
