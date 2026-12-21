"""Rational tests for the sign of a symmetric quadratic on a simplex."""
from fractions import Fraction as F


def matrix(rows):
    """Return K, from pairs of (frost,mask) rows in main and both arms."""
    main, both = rows
    assert len(main) == len(both) > 0
    levels = {F(0), F(1)}
    for arm in rows:
        for f, m in arm:
            assert len(f) == len(m) == 4
            assert all(isinstance(z, F) and 0 <= z <= 1 for z in (*f, *m))
            levels.update(f)
    knots = sorted(levels)
    # Inputs are exact binary ratios. Use one integer scale for each channel.
    scale = max(z.denominator for z in knots)
    gate = max(z.denominator for arm in rows for _, m in arm for z in m)
    ticks = [int(t * scale) for t in knots]
    assert all(F(x, scale) == t for x, t in zip(ticks, knots, strict=True))
    curves = {x: [9*x + 24*min(x, t) for t in ticks] for x in ticks}
    n = len(knots)
    upper = [[0] * n for _ in range(n)]
    for sign, arm in ((-1, main), (1, both)):
        for f, m in arm:
            weights = [z * gate for z in (-m[0], m[1], m[2], -m[3])]
            assert all(w.denominator == 1 for w in weights)
            contrast = [0] * n
            for value, weight in zip(f, weights, strict=True):
                w = int(weight)
                row = curves[int(value * scale)]
                for j, y in enumerate(row):
                    contrast[j] += w * y
            for i, x in enumerate(contrast):
                if x:
                    dst = upper[i]
                    sx = sign * x
                    for j in range(i, n):
                        dst[j] += sx * contrast[j]
    den = len(main) * (50 * scale * gate)**2
    return knots, [[F(upper[min(i,j)][max(i,j)], den) for j in range(n)] for i in range(n)]


def edge(a, b, c):
    """Minimize a*x² + 2*b*x*(1−x) + c*(1−x)² on [0,1]."""
    if b < min(a, c):
        x = (c-b) / (a+c-2*b)
        return c + (b-c)*x, x
    return min((a, F(1)), (c, F(0)))


def scaled_certificate(k):
    """Check positive row sums after symmetric scaling, using original units."""
    n = len(k)
    scale = max(abs(x) for row in k for x in row)
    diagonal = [row[i] for i, row in enumerate(k)]
    if min(diagonal) <= 0:
        return None
    negative = [[(j, -x) for j, x in enumerate(row) if i != j and x < 0]
                for i, row in enumerate(k)]
    d = [F(1)] * n
    for step in range(33):
        loss = [sum((x*d[j] for j, x in row), F(0)) for row in negative]
        margin = min(diagonal[i] - loss[i]/d[i] for i in range(n))
        if margin > 0:
            return step, margin, d
        if step < 32:
            d = [(scale + loss[i])/diagonal[i] for i in range(n)]
    return None


def classify(k):
    n = len(k)
    assert n and all(len(row) == n for row in k)
    assert all(isinstance(x, F) and x == k[j][i]
               for i, row in enumerate(k) for j, x in enumerate(row))
    lower = min((k[i][j], i, j) for i in range(n) for j in range(i, n))
    upper = min((v, i, j, x) for i in range(n) for j in range(i, n)
                for v, x in [edge(k[i][i], k[i][j], k[j][j])])
    assert lower[0] <= upper[0]
    if lower[0] > 0:
        return lower, upper, 'entries', None
    if upper[0] <= 0:
        return lower, upper, 'negative' if upper[0] < 0 else 'zero-witness', None
    cert = scaled_certificate(k)
    return lower, upper, 'scaled' if cert else 'unresolved', cert
