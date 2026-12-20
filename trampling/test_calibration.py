"""Exact observation overlap for two candidate histories and one reference."""
from fractions import Fraction as F
from itertools import combinations, product

from patch import HISTORIES, channels

HALF = F(1, 2)
BATCH = (F(1), HALF)
SPACED = (F(59, 62), F(55, 62))
M = F(17, 18)
DB = F(1, 36)
D = F(70, 2883)


def response(x, q):
    return (1-q)*x + q*x*x


def reading(sites, q):
    left, right = sites
    return (8*response(left, q) + response(right, q))/9


def ambiguous(t, a, b):
    """Intersect the calibration square with two bands, independently of the bound.

    Each row encodes u*q_batch + v*q_spaced <= c. The two observation
    rectangles can intersect iff both differences fit their error diameters.
    Every nonempty closed bounded polygon, even a segment or point, has
    a vertex at two nonparallel bounding lines.
    """
    rows = [(1, 0, 1), (-1, 0, -HALF), (0, 1, 1), (0, -1, -HALF)]
    for left, right, error in ((BATCH, SPACED, a), ((t, t), (t, t), b)):
        intercept = reading(left, 0) - reading(right, 0)
        u = reading(left, 1) - reading(left, 0)
        v = reading(right, 0) - reading(right, 1)
        rows.extend([(u, v, 2*error-intercept), (-u, -v, 2*error+intercept)])
    for (u, v, c), (r, s, d) in combinations(rows, 2):
        det = u*s - v*r
        if not det:
            continue
        qb, qs = F(c*s - d*v, det), F(d*u - c*r, det)
        if all(x*qb + y*qs <= z for x, y, z in rows):
            return True
    return False


def test():
    for name, sites in [('batch', BATCH), ('spaced', SPACED)]:
        assert tuple(x for x, _ in channels(HISTORIES[name])) == sites
        assert reading(sites, 0) == M
    assert reading(BATCH, 1) == M-DB
    assert reading(SPACED, 1) == M-DB-D
    assert reading(BATCH, F(1801, 1922)) == reading(SPACED, HALF)
    for i in range(32, 65):
        q = F(i, 64)
        assert reading(BATCH, q)-reading(SPACED, q) == D*q > 0
        assert response(reading(BATCH, 0), q) == response(reading(SPACED, 0), q)

    checks = 0
    for i in range(9):
        t = F(i, 8)
        k = t*(1-t)
        limit = D*k/(4*(k+DB))
        assert (limit == F(21, 3844)) == (t == HALF)
        assert limit <= F(21, 3844)
        for scale in (F(999, 1000), F(1), F(1001, 1000)):
            e = scale*limit
            assert ambiguous(t, e, e) == (e >= limit)
            checks += 1
        for j, h in product(range(6), repeat=2):
            a, b = D*j/16, k*D*h/(16*DB)
            overlap = ambiguous(t, a, b)
            assert overlap == (k == 0 or 2*a+2*DB*b/k >= D/2)
            if overlap:
                qb = HALF + max(F(0), D/2-2*a)/DB
                assert HALF <= qb <= 1
                assert abs(reading(BATCH, qb)-reading(SPACED, HALF)) <= 2*a
                assert abs(response(t, qb)-response(t, HALF)) <= 2*b
            checks += 1
    print(checks, 'exact overlap checks passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    test()
