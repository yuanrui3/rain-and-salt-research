"""Independent rational tests. No archived reports or surface evaluations."""
from fractions import Fraction as Q
from math import factorial
from enclose import S, Box, box, inner, span


def covers(b, x):
    assert b.lo <= x*S <= b.hi


def exponential(x):
    # Independent lower and upper sums for exp(x), 0 <= x <= 16.
    term = total = Q(1)
    for i in range(1, 101):
        term *= x/i
        total += term
    return total, total+2*term*x/101


def test():
    assert 2*S < 16**13*factorial(13)
    for x in (Q(0), Q(1, 13), Q(3, 2), Q(31, 5), Q(8)):
        a, b = exponential(2*x)
        bound = span(-x, x).tanh()
        for v in (a, b):
            for sign in (-1, 1):
                y = sign*(v-1)/(v+1)
                covers(bound, y)
                covers(box(sign*x).tanh(), y)
        assert box(x).tanh().hi-box(x).tanh().lo < S//10**10
        r = box(x).sqrt()
        assert r.lo**2 <= x*S*S <= r.hi**2
    for a, b in ((-7, -3), (-2, 1), (0, 8)):
        u, v = span(Q(a, 3), Q(b, 3)), span('0.7', '1.9')
        for x in (Q(a, 3), Q(b, 3)):
            for y in (Q(7, 10), Q(19, 10)):
                for z, q in ((u+v,x+y),(u-v,x-y),(u*v,x*y),(u/v,x/y)):
                    covers(z, q)
    for bad in (lambda: Box(5, 2), lambda: box(-1).sqrt(),
                lambda: box(1)/span(-1, 1), lambda: box(9).tanh(),
                lambda: inner([box(1)], [])):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError('invalid input accepted')

    # The midpoint ball can hold even when endpoint tangents disagree.
    for h in (0, 1, 2):
        scores = []
        for i in range(17):
            t = Q(i, 16)
            x, y = 2*t, 4*h*t*(1-t)
            z = x*(2-x)-y*y
            assert z == 1-(x-1)**2-y*y
            covers(inner([box(x), box(y)], [box(2-x), box(-y)]), z)
            scores.append(z)
        assert min(scores) == min(0, 1-h*h)
        assert scores[0] == scores[-1] == 0
    assert inner([box(2), box(4)], [box(2), box(-4)]).hi < 0
    # Retracing curve with identical endpoints and an excluded interior.
    assert inner([box(1)], [box(-1)]).hi < 0
    print('PASS rational arithmetic, Taylor bounds and endpoint geometry')


if __name__ == '__main__':
    test()
