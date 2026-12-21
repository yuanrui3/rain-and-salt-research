"""Signs of two-dimensional rational quadratic forms on a segment and plane."""
from fractions import Fraction as F


def value(g, t):
    a, b, c = g
    s = 1-t
    return a*s*s + 2*b*s*t + c*t*t


def extrema(g, end=F(1)):
    a, b, c = g
    q = a - 2*b + c
    vals = [a, value(g, end)]
    if q:
        t = F(a-b, q)
        if 0 < t < end:
            vals.append(value(g, t))
    return min(vals), max(vals)


def signs(lo, hi):
    if hi < 0:
        return 'negative'
    if lo > 0:
        return 'positive'
    if lo == hi == 0:
        return 'zero'
    if hi == 0:
        return 'nonpositive'
    if lo == 0:
        return 'nonnegative'
    return 'mixed'


def plane(g):
    a, b, c = g
    determinant = a*c-b*b
    if determinant < 0:
        return 'mixed'
    if determinant > 0:
        return signs(a, a)
    return signs(min(a+c, 0), max(a+c, 0))


def loss_bracket(forms):
    # A first zero can touch the axis without changing sign.
    def failing(t):
        return [i for i, g in enumerate(forms) if extrema(g, t)[1] >= 0]
    lo, hi = F(0), F(1)
    if failing(lo):
        return lo, lo, failing(lo)
    if not failing(hi):
        return None
    for _ in range(36):
        mid = (lo+hi)/2
        if failing(mid):
            hi = mid
        else:
            lo = mid
    assert not failing(lo) and hi-lo <= F(1, 10**8)
    ids = failing(hi)
    # Do not declare multiple assignments tied by rounding.
    if len(ids) > 1:
        assert all(forms[i] == forms[ids[0]] for i in ids)
    return lo, hi, ids


def test():
    cases = [
        ((-1,-1,-1), 'negative', 'nonpositive', None),
        ((0,0,0), 'zero', 'zero', F(0)),
        ((-1,1,-1), 'nonpositive', 'nonpositive', F(1,2)),
        ((-1,-1,0), 'nonpositive', 'mixed', F(1)),
        ((-3,5,-3), 'mixed', 'mixed', F(1,4)),
        ((-1,-2,-1), 'negative', 'mixed', None),
        ((1,0,1), 'positive', 'positive', F(0)),
        ((-1,0,-1), 'negative', 'negative', None),
    ]
    for g, cone, full, root in cases:
        assert signs(*extrema(g)) == cone and plane(g) == full
        bracket = loss_bracket([g])
        if root is None:
            assert bracket is None
        else:
            lo, hi, ids = bracket
            assert lo <= root <= hi and ids == [0]
    assert loss_bracket([(-1,1,-1),(-3,5,-3)])[-1] == [1]
    print('PASS eight quadratic forms and earliest joint loss')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
