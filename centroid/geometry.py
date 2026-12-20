"""Cellwise affine upper bounds for the two fixed receiver averages."""
from fractions import Fraction as F
from pathlib import Path
import sys

from test_moment import S, CAPS, bound, plane, secant

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'receiver'))
import cone

assert cone.S == S and cone.N == 2048
assert cone.A == (45, 0) and cone.B == (70, 60)
assert cone.RADII == (F(0), F(41, 40), F(41, 20))


def coordinates(view, boxes, upper):
    result = []
    for box in boxes:
        v, h, fresnel = cone.projection(view, box)
        result.append((v[not upper], h[upper], fresnel[upper]))
    return result


def intensity(k, data, upper):
    # P is stored in units of S cubed. Bound S/P in the other direction.
    multiplier = S**4
    output = []
    for v, h, _ in data:
        p = cone.denominator(k, v, h, not upper)
        assert p > 0
        output.append((multiplier+p-1)//p if upper else multiplier//p)
    return output


def support(g):
    cells = list(cone.cells(g))
    assert len(cells) == (132 if g else 1)
    a = coordinates(cone.A, cells, True)
    b = coordinates(cone.B, cells, False)
    assert max(t for _, _, t in a) < min(t for _, _, t in b)
    radius = cone.sin(g)[1]
    boxes = [(x, y) for x, y, _ in cells]
    if not g:
        assert not radius
        return boxes, radius, 0, (a, []), (b, [])
    rays = list(cone.rays(g))
    axes = [rays[i] for i in (1, 5, 9, 13)]
    inner = cone.sin(g*F(99, 100))[0]
    assert 0 < inner < radius
    assert axes[0][0][0] > 0 and axes[1][1][0] > 0
    assert axes[2][0][1] < 0 and axes[3][1][1] < 0
    return (boxes, radius, inner, (a, coordinates(cone.A, axes, True)),
            (b, coordinates(cone.B, axes, False)))


def envelopes(k, data, boxes, radius, inner, upper):
    grid, axes = data
    values = intensity(k, grid, upper)
    flat = max(values) if upper else min(values)
    assert flat > 0
    if not inner:
        return [flat]*len(CAPS)
    slope = secant(intensity(k, axes, upper), inner)
    intercept = plane(values, boxes, slope, upper)
    select = min if upper else max
    answers = [select(flat, bound(intercept, slope, radius, cap, upper)) for cap in CAPS]
    assert answers[-1] == flat and min(answers) > 0
    assert answers == sorted(answers, reverse=not upper)
    return answers


def ratios(g):
    boxes, radius, inner, a, b = support(g)
    for k in range(cone.N):
        high = envelopes(k, a, boxes, radius, inner, True)
        low = envelopes(k+1, b, boxes, radius, inner, False)
        yield tuple(F(x, y) for x, y in zip(high, low, strict=True))


def geometry():
    from independent import numeric
    brackets = {}
    previous = (HERE.parent/'aperture-balance'/'results.txt').read_text(encoding='ascii')
    prior = {}
    for row in previous.splitlines()[1:19]:
        radius, cap, low, high, _, _ = row.split()
        prior[F(radius), F(cap)] = F(low), F(high)
    assert len(prior) == 18
    for g in cone.RADII:
        expected = numeric(g)
        best = [(F(1), None) for _ in CAPS]
        count = 0
        for k, row in enumerate(ratios(g)):
            assert list(row) == sorted(row)
            for i, ratio in enumerate(row):
                assert abs(float(ratio)-expected[k, i]) <= 1e-9, (g, k, i)
                if ratio > best[i][0]:
                    best[i] = ratio, k
            count += 1
        assert count == cone.N
        previous_lower = F(1)
        for cap, (upper, index) in zip(CAPS, best, strict=True):
            lower, former_upper = prior[g, cap]
            assert previous_lower <= lower <= upper
            previous_lower = lower
            if not g:
                assert lower == upper == 1
            if cap == 1:
                assert abs(former_upper-upper) <= F(1, 10**15)
            brackets[g, cap] = lower, upper, index
    return brackets


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('PASS', len(geometry()), 'brackets and 18432 interval ratios')
