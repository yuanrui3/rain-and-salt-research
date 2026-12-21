"""Exact examples with a flat baseline, including nonseparable height fields."""
from fractions import Fraction as F
from itertools import product
from local_loop import aggregate, square


sites = tuple(product(range(3), repeat=2))
faces = tuple(product(range(2), repeat=2))
step = F(4, 7)
z = F(7, 9)


def normal(pair):
    x, y = pair
    result = (-z*x, -z*y, z)
    assert sum(v*v for v in result) == 1
    return result


def reconstruct(height, incoming):
    # Extend by one arbitrary slope component on each unobserved border.
    def read(x, y, dx, dy):
        a, b = (x, y), (x+dx, y+dy)
        if incoming:
            a, b = (x-dx, y-dy), (x, y)
        return height[b]-height[a] if a in height and b in height else step
    return {(x, y): (read(x, y, 1, 0), read(x, y, 0, 1)) for x, y in sites}


def small_slopes():
    # Analytic upper bound from the distance to vertical for each slope p
    # is |p|, so H <= 2s. A rational lower bound on z suffices.
    for power in (1, 3, 6, 9):
        s = F(1, 10**power)
        low = 1/(1+s*s)
        assert low**2*(1+2*s*s) <= 1
        slopes = {(0, 0): (s, -s), (1, 0): (0, s), (0, 1): (-s, 0)}
        _, bound = square(slopes, dict.fromkeys(slopes, low), 0, 0)
        assert (2*s*(1-3*s))**2 <= bound <= (2*s)**2
        # For this s, replacing 2 by 2-6s already exceeds the upper bound.
        assert low**2*4*s/(2-6*s+low*4*s) > 2*s


def main():
    small_slopes()
    vertical = dict.fromkeys(sites, z)
    target = {(x, y): (step*(-1)**y, -step*(-1)**x) for x, y in sites}
    n = 0
    for incoming in (False, True):
        bounds = [square(target, vertical, *face, incoming) for face in faces]
        used, first = bounds[0]
        missing = (0, 0) if incoming else (1, 1)
        assert used == set(faces)-{missing}
        assert first == (z*z*4*step/(2+z*4*step))**2 > 0
        altered = dict(vertical)
        altered[2, 2] = F(1, 10000)
        other = dict(target)
        other[2, 2] = (9999, 0)
        assert square(other, altered, 0, 0, incoming) == bounds[0]
        total = aggregate((F(1, 3), row) for row in bounds)
        try:
            aggregate((F(1, 2), row) for row in bounds)
        except ValueError:
            pass
        else:
            raise AssertionError('overcounted center')
        # Alternating parity gives steps of magnitude 4/7 on every edge.
        for signs in product((-1, 1), repeat=4):
            sign = iter(signs)
            heights = {p: step*next(sign) if sum(p) % 2 else 0 for p in sites}
            slopes = reconstruct(heights, incoming)
            error = {p: sum((a-b)**2 for a, b in zip(normal(target[p]), normal(slopes[p])))
                     for p in sites}
            assert total <= sum(error.values())
            for face, (group, bound) in zip(faces, bounds):
                assert square(slopes, vertical, *face, incoming)[1] == 0
                assert bound <= sum(error[p] for p in group)
                n += 1
    print('PASS', n, 'square bounds across both stencils')


if __name__ == '__main__':
    main()
