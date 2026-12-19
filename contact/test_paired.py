"""Check the common-scale projection by independent vertex enumeration."""

from fractions import Fraction as F
from itertools import combinations, product

from paired import solve


def check(ok):
    if not ok:
        raise AssertionError('calibration check failed')


def det(a, b, c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1]) +
            a[1]*(b[2]*c[0]-b[0]*c[2]) +
            a[2]*(b[0]*c[1]-b[1]*c[0]))


def vertices(obs, box):
    # Rows encode A*(k,kp,kq) <= b. All test-grid coefficients are integers.
    rows = []
    for a, (lo, hi) in zip(((4, -3, 0), (4, 3, 0), (4, 0, -3), (4, 0, 3)), obs):
        rows.extend([(*a, hi), (*(-v for v in a), -lo)])
    (s, t), (u, v) = box
    rows.extend([(s, -1, 0, 0), (-t, 1, 0, 0), (u, 0, -1, 0), (-v, 0, 1, 0)])
    found = []
    for i, j, m in combinations(rows, 3):
        a, b, c, r = zip(i, j, m)
        den = det(a, b, c)
        if not den:
            continue
        k, x, y = det(r, b, c), det(a, r, c), det(a, b, r)
        if den < 0:
            den, k, x, y = -den, -k, -x, -y
        if all(w*k+l*x+n*y <= rhs*den for w, l, n, rhs in rows):
            found.append(F(k, den))
    return (min(found), max(found)) if found else None


def verify(obs, box):
    a, b, common = solve(obs, box)
    if common is None:
        return a, b, None
    (low, high), (k, p, q) = common
    check(a and b and 0 < low <= k <= high)
    check(a[0] <= low <= high <= a[1] and b[0] <= low <= high <= b[1])
    check(box[0][0] <= p <= box[0][1] and box[1][0] <= q <= box[1][1])
    for (l, r), value in zip(obs, (4-3*p, 4+3*p, 4-3*q, 4+3*q)):
        check(l <= k*value <= r)
    return a, b, (low, high)


def main():
    full = ((-1, 1),)*2
    options = ((1, 1), (2, 2), (4, 4), (1, 2), (2, 4))
    for label, box in [('full', full), ('flat', ((0, 0),)*2),
                       ('restricted', ((0, 1), (-1, 0)))]:
        joint = extra = failure = singleton = 0
        for obs in product(options, repeat=4):
            a, b, common = verify(obs, box)
            check(common == vertices(obs, box))
            check(verify(obs[2:]+obs[:2], box[::-1]) == (b, a, common))
            bright = tuple((7*x, 7*y) for x, y in obs)
            for old, new in zip((a, b, common), verify(bright, box)):
                check(new == (None if old is None else tuple(7*y for y in old)))
            if common is not None:
                joint += 1
                singleton += common[0] == common[1]
            elif a and b:
                extra += 1
            else:
                failure += 1
        check(joint+extra+failure == 625 and singleton > 0)
        print(label, 'joint', joint, 'singleton among joint', singleton,
              'extra rejections', extra, 'pair failures', failure)
    obs = ((1, 1),)*2 + ((2, 2),)*2
    a, b, common = verify(obs, full)
    check(a == (F(1, 4),)*2 and b == (F(1, 2),)*2 and common is None)
    bad = [((x, *obs[1:]), full) for x in [None, (0, 1), (-1, 1), (2, 1), (True, 2)]]
    bad += [(obs[:-1], full), (obs, None), (obs, ((-2, 0), (0, 0))),
            (obs, ((0, 0), (1, 2))), (obs, ((0, 0), (1, 0)))]
    for args in bad:
        try:
            solve(*args)
        except ValueError:
            continue
        raise AssertionError('invalid observation')
    print('PASS 1875 vertex comparisons, witness, axis swap, scaling, malformed', len(bad))


if __name__ == '__main__':
    main()
