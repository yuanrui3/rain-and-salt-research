"""Exact geometry of coordinatewise monotone paths for continuous frost."""
from fractions import Fraction as F
from itertools import product

A = F(17, 20)
ONE = (F(1), F(1))


def smooth(x):
    return x*x*(3-2*x) if x < 1 else F(1)


def value(p):
    return A*p[1]*smooth(p[0])


def difference(p, q):
    return q[0]-p[0], q[1]-p[1]


def secant(path):
    (x, _), (y, _) = path
    if x == y:
        return 6*x*(1-x) if x < 1 else F(0)
    return (smooth(y)-smooth(x))/(y-x)


def via(path, theta):
    """Change rime partly before thickness and partly after it."""
    (x, r), (y, t) = path
    assert -1 <= theta <= 1
    last = (1+theta)*F(1, 2)
    height = r+(1-last)*(t-r)
    return A*height*secant(path), A*((1-last)*smooth(x)+last*smooth(y))


def allocation(w, d, masks, choices):
    g, h = (via(path, k) for path, k in zip((w, d), choices))
    a, b = difference(*w), difference(*d)
    m, n = masks
    c = sum((m*g[i]+n*h[i])*(a[i]-b[i]) for i in (0, 1))/2
    s = sum((m*g[i]-n*h[i])*(a[i]+b[i]) for i in (0, 1))/2
    direct = m*(value(w[1])-value(w[0]))-n*(value(d[1])-value(d[0]))
    assert c+s == direct
    return c, s


def interval(w, d, masks):
    a, b = difference(*w), difference(*d)
    c, shared = allocation(w, d, masks, (0, 0))
    scale = masks[0]*secant(w)+masks[1]*secant(d)
    radius = A*abs(a[0]*b[1]-a[1]*b[0])*scale/4
    return c-radius, c+radius, c+shared


def witness():
    start = (F(0), F(0))
    w = start, (F(1), F(1, 2))
    d = start, (F(1, 2), F(7, 8))
    for sign, expected in ((-1, (23, -7)), (0, (8, 8)), (1, (-7, 23))):
        def rule(path):
            return sign*max(-1, min(1, difference(*path)[0]))*F(1, 4)
        for path in (w, d):
            assert via(path, rule(path)) == via(path[::-1], rule(path[::-1]))
        terms = allocation(w, d, ONE, (rule(w), rule(d)))
        assert tuple(256*z/A for z in terms) == expected
    print('PASS bounded monotone witness, C and S exchange signs, D fixed')


def check():
    points = list(product(map(F, ('0', '1/2', '1', '5/4')), map(F, ('0', '1'))))
    paths = list(product(points, repeat=2))
    for path in paths:
        for theta in (-1, F(-1, 3), 0, 1):
            g = via(path, theta)
            assert g == via(path[::-1], -theta)
            assert 0 <= g[0] <= 3*A/2 and 0 <= g[1] <= A
    count = 0
    for i, (w, d) in enumerate(product(paths, repeat=2)):
        masks = (ONE, (F(0), F(2, 3)), (F(3, 4), F(1, 8)))[i % 3]
        low, high, total = interval(w, d, masks)
        corners = [allocation(w, d, masks, t)[0] for t in product((-1, 1), repeat=2)]
        assert (low, high) == (min(corners), max(corners))
        assert interval(d, w, masks[::-1]) == (-high, -low, -total)
        assert interval(w[::-1], d[::-1], masks) == (-high, -low, -total)
        count += 1
    print('PASS', count, 'rational path pairs including saturation and stationary axes')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    witness()
    check()
