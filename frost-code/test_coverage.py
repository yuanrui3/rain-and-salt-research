"""Invented slopes and increments only. Does the mask bound need its hypotheses?"""
from math import dist, hypot, sqrt
from itertools import product


def direction(s, g):
    x, y = s
    u = (g*x, g*y, 1.)
    return tuple(t/hypot(*u) for t in u)


def check(s, v):
    a, b = (x*x+y*y for x, y in (s, v))
    h = sqrt(a*b)
    c = sum(x*y for x, y in zip(s, v))
    diff = dist(s, v)**2
    bracket = c*(a+b)-2*a*b
    assert abs(h*diff-bracket-(h-c)*(a+b+2*h)) < 1e-14
    old = 0.
    for k in range(33):
        g = k/32
        assert -diff+g*g*bracket <= 1e-14
        d = dist(direction(s, g), direction(v, g))
        assert old <= d+1e-14
        old = d


def run():
    grid = list(product((-.21, -.1, 0., .1, .21), repeat=2))
    for s, v in product(grid, repeat=2):
        check(s, v)
    for a, b, g in product((0., .18, .42, .66), (0., .18, .42, .66), (0., .25, .6, 1.)):
        assert abs(abs((.09+g*a)-(.09+g*b))-g*abs(a-b)) < 1e-14
    # A steep parallel pair peaks before full coverage.
    def d(g):
        return dist(direction((2., 0.), g), direction((3., 0.), g))
    assert d(1/sqrt(6)) > d(1.)
    # Identical inputs can disagree if their two masks differ.
    u = (.21, .21)
    assert dist(direction(u, 0.), direction(u, 1.)) > .2
    print('PASS 625 invented slope pairs, roughness scaling and two counterexamples')


if __name__ == '__main__':
    run()
