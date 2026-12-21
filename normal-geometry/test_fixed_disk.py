"""Exact checks without any fitted inputs."""
from fractions import Fraction as F
from itertools import product
from math import comb
from random import Random

from fixed_disk import classify, coefficients, point, split, value


def bernstein(b, t):
    return sum(x*comb(4, i)*t**i*(1-t)**(4-i) for i, x in enumerate(b))


def cases():
    # The entire circle is positive, but a small interior disk is negative.
    shifted = (16, 0, 16, -8, 0, 3)
    u, w, _ = classify([shifted], 0)
    assert u == 0 and w == {1: (0, 0), -1: (F(1, 2), 0)}
    linear = (0, 0, 0, 2, 0, 3)
    u, w, _ = classify([linear], 0)
    assert u == 0 and w[-1] == (-1, 0)
    # x² and 1-x² touch zero on different sets.
    for m in [(1, 0, 0, 0, 0, 0), (-1, 0, 0, 0, 0, 1)]:
        u, w, _ = classify([m], 0)
        assert not u and set(w) == {1}
    zero = (0,)*6
    assert classify([zero], 0)[:2] == (0, {})
    epsilon = F(1, 10**25)
    tiny = (*zero[:5], epsilon)
    assert classify([tiny], epsilon)[:2] == (0, {})
    assert classify([tiny], epsilon/2)[0] == 1
    assert classify([tiny, (*zero[:5], -epsilon)], 0)[:2] == (0, {})
    # Strictly positive everywhere. Initial coefficients need subdivision.
    positive = (1, 0, 0, 0, 0, F(1, 100))
    assert classify([positive], 0)[0] == 1
    assert not classify([positive], 0, budget=0)[0]
    tilted = (1, -1, 1, 0, 0, F(1, 100))
    assert not classify([tilted], 0, depth=0)[0]
    assert not classify([tilted], 0, budget=1)[0]
    assert classify([tilted], 0)[0] == 1
    assert classify([tuple(-x for x in tilted)], 0)[0] == -1


def identities():
    rng = Random(41)
    total = 0
    for _ in range(32):
        m = tuple(F(rng.randrange(-20, 21), rng.randrange(1, 5)) for _ in range(6))
        for signs in product((-1, 1), repeat=2):
            b = coefficients(m, signs)
            left, right = split(b)
            # Five distinct inputs identify each polynomial of degree at most four.
            for i in range(5):
                t = F(i, 4)
                x, y = point(signs, t)
                assert x*x+y*y == 1
                assert bernstein(b, t) == value(m, (x, y))*(1+t*t)**2
                assert bernstein(left, t) == bernstein(b, t/2)
                assert bernstein(right, t) == bernstein(b, (1+t)/2)
                total += 1
        uniform, witnesses, _ = classify([m], F(1, 64))
        for sign, p in witnesses.items():
            assert dot(p) <= 1 and sign*value(m, p) > F(1, 64)
        if uniform:
            for x, y in product(range(-8, 9), repeat=2):
                if x*x+y*y <= 64:
                    assert uniform*value(m, (F(x, 8), F(y, 8))) > F(1, 64)
    return total


def dot(p):
    return sum(x*x for x in p)


if __name__ == '__main__':
    cases()
    print('PASS', identities(), 'rational circle checks, interior minima and inconclusive searches')
