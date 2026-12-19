"""Independent rational vertex check for excluded-light predictions."""

from fractions import Fraction as F
from itertools import combinations, product

from missing import predict
from paired import solve
from test_paired import check, det


def vertices(obs, box, missing):
    (s, t), (u, v) = box
    lamps = ((4, -3, 0), (4, 3, 0), (4, 0, -3), (4, 0, 3))
    rows = [(s, -1, 0, 0), (-t, 1, 0, 0), (u, 0, -1, 0), (-v, 0, 1, 0)]
    for i, (lo, hi) in obs.items():
        x, y, z = lamps[i]
        rows.extend([(x, y, z, hi), (-x, -y, -z, -lo)])
    found = []
    for face in combinations(rows, 3):
        x, y, z, rhs = zip(*face)
        den = det(x, y, z)
        if den == 0:
            continue
        k, p, q = det(rhs, y, z), det(x, rhs, z), det(x, y, rhs)
        if den < 0:
            den, k, p, q = -den, -k, -p, -q
        if all(a*k+b*p+c*q <= d*den for a, b, c, d in rows):
            a, b, c = lamps[missing]
            found.append(F(a*k+b*p+c*q, den))
    return (min(found), max(found)) if found else None


def grid():
    options = ((1, 1), (2, 2), (4, 4), (1, 2), (2, 4))
    checks = 0
    for label, box in [('full', ((-1, 1),)*2), ('flat', ((0, 0),)*2),
                       ('restricted', ((0, 1), (-1, 0)))]:
        widths = []
        for i in range(4):
            for triple in product(options, repeat=3):
                obs = dict(zip([j for j in range(4) if j != i], triple))
                result = predict(obs, box, i)
                check(result == vertices(obs, box, i))
                scaled = {j: (a*3, b*3) for j, (a, b) in obs.items()}
                check(predict(scaled, box, i) ==
                      (None if result is None else tuple(3*x for x in result)))
                if result is not None:
                    widths.append(result[1]-result[0])
                for test in options:
                    readings = [obs.get(j, test) for j in range(4)]
                    feasible = solve(readings, box)[2] is not None
                    overlaps = result is not None and max(result[0], test[0]) <= min(result[1], test[1])
                    check(feasible == overlaps)
                    checks += 1
        print(label, 'feasible', len(widths), 'infeasible', 500-len(widths),
              'singleton', widths.count(0), 'max width', max(widths))
    print('fourth interval compatibility checks', checks)


def negative():
    values = (25, 31, 27, 29)
    box = ((-1, 1),)*2
    for i in range(4):
        obs = {j: (v, v) for j, v in enumerate(values) if j != i}
        bounds = predict(obs, box, i)
        check(bounds == (values[i],)*2 and bounds[1] < 32)
    print('asynchronous exact predictions 4 of 4, correct common-time predictions 0 of 4')
    bad = [(obs, box, 2), (obs, box, True), (obs, box, 4), (obs, box, -1),
           ({**obs, 3: (29, 29)}, box, 3), ({0: (25, 25)}, box, 3),
           ({**obs, 0: (0, 1)}, box, 3), ({**obs, 1: None}, box, 3),
           (obs, ((-1, 2), (0, 0)), 3), (obs, None, 3)]
    for args in bad:
        try:
            predict(*args)
        except ValueError:
            continue
        raise AssertionError('invalid input accepted')
    print('malformed rejected', len(bad))


if __name__ == '__main__':
    grid()
    negative()
