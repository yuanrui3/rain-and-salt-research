"""Synthetic shortest-rotation paths with bounded tilt and step size."""
from itertools import product
from pathlib import Path
from math import (acos, asin, atan2, ceil, cos, degrees, dist, hypot, pi,
                  radians, sin, sqrt, tan)

from test_loop import cross, dot, frame
from turn_bound import S, graph, upper

Z = (0., 0., 1.)
X = (1., 0., 0.)


def point(tilt, az):
    return sin(tilt)*cos(az), sin(tilt)*sin(az), cos(tilt)


def edge(a, b, turn):
    v = tan(a/2)*tan(b/2)
    return 2*atan2(v*sin(turn), 1+v*cos(turn))


def angle(x, y):
    return atan2(hypot(*cross(x, y)), dot(x, y))


def measured(path):
    v = frame(path, X)
    assert abs(v[2]) < 1e-12 and abs(hypot(*v)-1) < 1e-12
    return atan2(v[1], v[0])


def close(a, b):
    assert abs(a-b) < 1e-12, (a, b)


def rim(beta, gamma):
    r = tan(beta/2)
    return min(acos(-r*r), 2*asin(min(1., sin(gamma/2)/sin(beta))))


def check_edge():
    total = 0
    for beta in map(radians, (.01, 10, 50, 85)):
        for i, j, k in product(range(6), range(6), range(-24, 25)):
            a, b, d = beta*i/5, beta*j/5, pi*k/24
            p, q = point(a, .33), point(b, .33+d)
            actual = measured([Z, p, q, Z])
            close(actual, edge(a, b, d))
            separation = angle(p, q)
            c, h = cos(beta), separation/2
            upper = sin(h)*sqrt(max(0., cos(h)**2-c*c))/(cos(h)**2+c)
            assert tan(abs(actual)/2) <= upper+1e-12
            assert abs(actual) <= edge(beta, beta, rim(beta, separation))+1e-12
            total += 1
    print('PASS', total, 'frame transports, edge identity and turn limits')


def witness(n, beta, gamma, j, increment):
    path = [point(beta*i/j, 0) for i in range(j+1)]
    legs = n-2*j
    path += [point(beta, increment*i) for i in range(1, legs+1)]
    path += [point(beta*i/j, increment*legs) for i in reversed(range(j))]
    assert len(path) == n+1 and path[0] == path[-1] == Z
    assert max(angle(p, Z) for p in path) <= beta+1e-12
    assert max(angle(p, q) for p, q in zip(path, path[1:])) <= gamma+1e-12
    actual = measured(path)
    target = legs*edge(beta, beta, increment)
    close(cos(actual), cos(target))
    close(sin(actual), sin(target))
    return actual


def finite_search():
    # Enumerate all four-step paths over the same small alphabet. Compute
    # orientations directly, including paths that return early to vertical.
    beta = radians(25)
    d = rim(beta, pi)
    points = [Z]+[point(t, k*d) for t in (beta/2, beta) for k in range(-2, 3)]
    values = [measured((Z,)+middle+(Z,)) for middle in product(points, repeat=3)]
    bound = 4*asin(tan(beta/2)**2)
    close(min(values), -bound)
    close(max(values), bound)
    print('PASS', len(values), 'closed paths including both maximizers')


def code_error(span, k):
    # Check the edge of every bin against all reconstruction vectors.
    n = 2**k
    centres = [point(pi/2, span*((2*i+1)/n-1)) for i in range(n)]
    worst = max(min(dist(point(pi/2, span*(2*i/n-1)), v) for v in centres)
                for i in range(n+1))
    close(worst, 2*sin(span/(2*n)))
    return worst


def check_examples():
    for n, tilt, turn, bits in ((60, 10, 180, 7), (60, 10, 2, 4),
                                (9, 70, 180, 9), (2, 10, 10, 0)):
        j, beta, gamma = ceil(tilt/turn), radians(tilt), radians(turn)
        d = rim(beta, gamma)
        w = edge(beta, beta, d)
        if turn == 180:
            close(w, 2*asin(tan(beta/2)**2))
        for i in range(-16, 17):
            witness(n, beta, gamma, j, i*d/16)
        lo, hi = [min(pi, (n-2*k)*w) for k in (j, 1)]
        if bits:
            assert code_error(lo, bits-1) > .01
        if bits == 4:
            assert code_error(hi, bits) > .01  # Loose outer bound fails.
            assert upper(160) == 159303517864
            hi = upper(160)/S
        assert code_error(hi, bits) < .01
        if bits == 7:
            assert round(degrees(d), 3) == 90.439 and round(degrees(hi), 3) == 50.873
            assert round(100*code_error(hi, 6), 4) == 1.3873
            assert round(100*code_error(hi, 7), 4) == .6937
        if bits == 4:
            assert round(lo, 5) == .15194 and round(hi, 5) == .15930
        print('PASS steps', n, 'tilt', tilt, 'turn', turn, 'bits', bits)


def audit_envelope():
    # Independent floating calculation with the exact cosines, maximizing
    # two symmetric half paths that meet at step 30.
    n = 160
    edges = graph(n)
    levels = [cos(radians(i/16)) for i in range(n+1)]
    s = sin(radians(1))**2
    costs = {}
    for i, row in enumerate(edges):
        assert [j for j, _ in row] == [j for j in range(n) if abs(i-j) <= 33]
        for j, rounded in row:
            mean = (levels[i+1]+levels[j+1])/2
            gap = max(0., levels[min(i, j)+1]-levels[max(i, j)])/2
            def quadratic(x):
                return x*(1-mean**2-x)
            top = max(quadratic(x) for x in (0, s, min(s, (1-mean**2)/2)))
            weight = 2*sqrt(max(0., top-(1-s)*gap**2))/(1-s+mean)
            assert weight <= rounded/S+1e-15
            costs[i, j] = weight
    f = [0. if i <= 32 else -1. for i in range(n)]
    for step in range(29):
        f = [max(f[j]+costs[i, j] for j, _ in row) for i, row in enumerate(edges)]
    check = 2*max(f)
    assert 0 <= upper(n)/S-check < 1e-8
    print('PASS independent symmetric envelope and all admissible bin pairs')


def report():
    text = Path(__file__).with_name('Cap.md').read_text()
    rows = [line for line in text.splitlines() if line.startswith('| ')][1:]
    assert len(rows) == 4
    for n, line in zip((40, 80, 100, 160), rows, strict=True):
        assert line == f'| {n} | 0.{upper(n):012d} |'
    assert '0.159303517864 / 16 < 0.01' in text
    print('PASS all four outward bounds in the report')


if __name__ == '__main__':
    check_edge()
    finite_search()
    check_examples()
    audit_envelope()
    report()
