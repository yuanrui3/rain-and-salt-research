"""Retrospective normal bound conditional on the archived projection errors."""
from fractions import Fraction as F
from itertools import product
from math import floor as round_down, ceil as round_up
from report import HERE, parse

Z = F(95, 100)
V, M = 221, 412
EPS = F(1, 10**12)


def floor(s):
    if s < 0:
        raise ValueError('negative RMS')
    a = F(1365, 1000)*s
    return a*Z**2/(1+15*a*Z)


def independent(s, lower):
    # Verify with integer counts. Replacing sqrt(V) by 15 also
    # shrinks the right side of the inequality before division.
    assert 0 <= 15*lower < Z
    assert V*lower**2 <= M*s**2*Z**2*(Z-15*lower)**2


def rows(data):
    for key, (_, values, _) in data.items():
        s = max(F(0), F(values['Limit'][0])-EPS)
        lower = floor(s)
        independent(s, lower)
        for name in ('Height', 'Limit'):
            assert lower <= F(values[name][1])+EPS
        upper = F(values['Direct'][1])+EPS
        yield key, lower, upper, lower > upper


def checks():
    from trace import inputs
    assert V < 15**2 and F(1365, 1000)**2*V < M
    assert Z**2*(1+2*F(21,100)**2) < 1
    n = 0
    for _, _, branch in inputs():
        assert (branch[:, :, 2] >= float(Z)).all()
        n += branch.shape[0]*branch.shape[1]
    assert n == 2*3*9*221
    return n


def rational_cases():
    # Rational points on the upper unit hemisphere via stereographic coordinates.
    def points(grid, minimum):
        for a,b in product(grid, repeat=2):
            s = a*a+b*b
            if s >= 1 or 1-s < minimum*(1+s):
                continue
            yield 2*a/(1+s), 2*b/(1+s), (1-s)/(1+s)
    count = 0
    for u in points([F(k, 10) for k in range(-2,3)], Z):
        for v in points([F(k, 100) for k in (-99,-80,-60,-30,0,30,60,80,99)], 0):
            chord = sum((a-b)**2 for a,b in zip(u,v))
            dot = sum(a*b for a,b in zip(u,v))
            slopes = sum((u[i]/u[2]-v[i]/v[2])**2 for i in range(2))
            determinant = u[0]*v[1]-u[1]*v[0]
            assert chord == (1-dot)**2 + determinant**2 + (u[2]*v[2])**2*slopes
            assert (u[2]-v[2])**2 <= chord
            count += 1
    # Flat target versus predicted normal (4/5,0,3/5). Ignoring the
    # predicted vertical component would imply a false lower bound.
    assert F(4,5) < Z**4*F(4,3)**2
    for s in (F(0), F(1, 10**12), F(1, 100), F(1), F(10**6)):
        independent(s, floor(s))
    return count


def down(q):
    return f'{round_down(q*10**9)/10**9:.9f}'


def up(q):
    return f'{round_up(q*10**9)/10**9:.9f}'


def main():
    print('checked rational pairs', rational_cases(), 'branch normals', checks())
    print('time material edges normal_floor_down direct_upper_up decision')
    data = parse((HERE/'scores.txt').read_text())
    for key, lower, upper, clear in rows(data):
        print(*key, down(lower), up(upper), 'separated' if clear else 'unresolved')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
