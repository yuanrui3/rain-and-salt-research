"""Exercise the two bounds with constructed signed fields only."""
from math import fsum
from random import Random

from hemisphere import moment
from horizon import unit
from horizon_gap import bounds


def direct(field, h):
    normals, weights = field
    return fsum(a*b*moment(x, y, h) for x, a in zip(normals, weights)
                for y, b in zip(normals, weights))


def check():
    rng = Random(547)
    def draw():
        return unit([rng.gauss(0, 1) for _ in range(3)])

    def field():
        return [draw() for _ in range(4)], (1, -1, -1, 1)

    a = field()
    assert bounds(a, a)[2:] == (0, 0, 0)
    flat = ([(0, 0, 1)], [0])
    corners = [(i*.60, j*.48, .64) for j in (1, -1) for i in (1, -1)]
    b = (corners, (1, -1, -1, 1))
    assert bounds(flat, b)[-1] < -0.08
    assert bounds(b, flat)[-2] > 0.08
    up, down = (0, 0, 1), (0, 0, -1)
    x, y = ([up], [1]), ([down], [1])
    d, _, _, lo, hi = bounds(x, y)
    assert abs(d) < 1e-15 and lo <= -1/3 and hi >= 1/3
    assert direct(x, up)-direct(y, up) == 1/3
    assert direct(x, down)-direct(y, down) == -1/3
    for _ in range(12):
        x, y = field(), field()
        d, r, s, lo, hi = bounds(x, y)
        for _ in range(15):
            h = draw()
            gap = direct(x, h)-direct(y, h)
            assert lo-1e-13 <= gap <= hi+1e-13
            assert abs(gap-d) <= r+1e-13 and abs(gap-d) <= s+1e-13
    try:
        bounds(x, y, lambda _: (1., -1e-18))
    except ArithmeticError:
        pass
    else:
        raise AssertionError('negative energy must be investigated')
    print('PASS two bounds, strict win and loss, axial reversal, 180 polygon checks')


if __name__ == '__main__':
    check()
