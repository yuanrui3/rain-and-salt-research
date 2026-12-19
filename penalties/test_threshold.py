"""Exhaustive and mixed-grid checks of the threshold calculation."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm

from threshold import comparison, distribution, segments, v, variance


def check(ok):
    if not ok:
        raise AssertionError('offset check failed')


def contrast(x):
    return (x[0]-x[1])-(x[2]-x[3])


def direct(values, u):
    return contrast([int(x+u) for x in values])


def validate(x):
    span = lcm(*(a.denominator for a in x))
    masses = distribution(x)
    reference = Counter()
    blocks = list(segments(x))
    for i in range(span):
        u = F(i, span)
        y = direct(x, u)
        reference[y] += 1
        check(y == direct(x, u+F(1, 2*span)))
        check([k for a, b, (k,) in blocks if a <= u < b] == [y])
    check(masses == {k: F(n, span) for k, n in reference.items()})
    check(sum(masses.values()) == 1 and max(masses)-min(masses) <= 2)
    mean = sum(k*w for k, w in masses.items())
    second = sum(k*k*w for k, w in masses.items())
    var = variance(x)
    check(mean == contrast(x) and var == second-mean**2 and 0 <= var <= 1)
    check(distribution(x[::-1]) == masses)
    check(distribution(x[2:]+x[:2]) == {-k: w for k, w in masses.items()})
    default = direct(x, F(1, 2))
    check([k for a, b, (k,) in blocks if a <= F(1, 2) < b] == [default])
    return mean, second, var, masses, default


def main():
    tally = Counter()
    highest = F(-1)
    for x in product([F(i, 4) for i in range(80, 89)], repeat=4):
        mean, second, var, masses, default = validate(x)
        independent = sum(map(v, x))
        tally['all'] += 1
        tally['null'] += mean == 0
        tally['broken'] += mean == 0 and default != 0
        tally['possible'] += mean == 0 and second > 0
        tally['reverse'] += mean*default < 0
        tally['some'] += any(k*mean < 0 for k in masses)
        tally['lower'] += var < independent
        tally['tie'] += var == independent
        tally['higher'] += var > independent
        highest = max(highest, var)
    check(tally['lower']+tally['tie']+tally['higher'] == tally['all'] == 9**4)
    print('records', tally['all'], 'continuous zero', tally['null'],
          'nonzero at half', tally['broken'], 'nonzero somewhere', tally['possible'])
    print('opposite at half', tally['reverse'], 'opposite somewhere', tally['some'])
    print('variance vs independent lower', tally['lower'], 'equal', tally['tie'],
          'higher', tally['higher'], 'maximum', highest)
    for x in [(0, 255, 255, 0), (0, 0, 0, 0), (F(1, 2),)*4,
              (F(1, 3), F(5, 7), F(32, 5), F(51, 4))]:
        validate(x)

    a = (F(81, 4), 20, 20, 20)
    b = (F(83, 4), F(81, 4), 20, 20)
    count = [0, 0, 0]
    for i in range(4):
        x, y = direct(a, F(i, 4)), direct(b, F(i, 4))
        count[1+(abs(y) > abs(x))-(abs(y) < abs(x))] += 1
    widths = comparison(a, b)
    check(widths == tuple(F(n, 4) for n in count))
    print('squares continuous', contrast(a)**2, contrast(b)**2,
          'at half', direct(a, F(1, 2))**2, direct(b, F(1, 2))**2)
    print('second square lower equal higher', *widths)
    bad = [None, (), a[:3], (*a, 1), (True, 1, 2, 3), (-1, 2, 3, 4),
           (256, 1, 2, 3), (1.0, 0, 0, 0), (None, 1, 2, 3)]
    for item in bad:
        try:
            distribution(item)
        except ValueError:
            continue
        raise AssertionError('invalid accepted')
    print('PASS mixed denominators, coincident jumps, endpoints, invalid rejected', len(bad))


if __name__ == '__main__':
    main()
