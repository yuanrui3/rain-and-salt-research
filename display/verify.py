"""Independent geometry and tests for strict crossings and exact ties."""
from fractions import Fraction as F
from math import isclose, sqrt
from study import check, difference, lights, mixed, partition, render, validate


def geometry():
    for key, yz in lights():
        y, z = map(float, yz)
        x = sqrt(1-z*z) if key.endswith('X') else 0.
        light = (x, y, z)
        half = (x, y, z+1)
        norm = sqrt(sum(t*t for t in half))
        for model in 'RNW':
            pair = render(yz, model)
            for side, exact in zip((1, -1), pair):
                n = (0, 0, 1) if model == 'N' else (0, side*.28, .96)
                p = 4 if model == 'W' else 2
                cosine = sum(a*b for a, b in zip(n, light))
                bisector = sum(a*b for a, b in zip(n, half))/norm
                value = (p+2)/8*cosine*bisector**p
                check(isclose(value, float(exact), rel_tol=0, abs_tol=2e-15), '3D')


def crossings():
    # N has error one, W falls from two to zero then rises back to two.
    c, p = tuple(map(F, (1, 1, 2, 2))), tuple(map(F, (1, 1, -2, -2)))
    grid = partition(c, p)
    check(grid == [F(i, 4) for i in range(5)], 'two roots')
    validate(c, p, grid, [])
    try:
        validate(c, p, [F(0), F(1)], [])
    except ValueError as err:
        check(str(err) == 'affinity', 'wrong defect')
    else:
        raise ValueError('lost crossing accepted')
    # Identical absolute residuals give a full interval of ties.
    tied = tuple(map(F, (1, -2, -1, 2)))
    other = tuple(map(F, (2, 1, -2, -1)))
    points = partition(tied, other)
    validate(tied, other, points, [])
    for w in points:
        check(difference(mixed(tied, other, w)) == 0, 'tie interval')


if __name__ == '__main__':
    geometry()
    crossings()
    print('PASS 54 intensities, double crossing, missing break and tie interval')
