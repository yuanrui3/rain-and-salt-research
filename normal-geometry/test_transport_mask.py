"""Bound angles by alternating series and add the wrong endpoints directly."""
from decimal import Decimal as D, localcontext
from pathlib import Path
from transport_mask import inspect
from math import acos, asin


def arctangent(t):
    assert 0 < t < 1
    value, term = D(0), t
    for i in range(400):
        value += term/(2*i+1)
        term *= -t*t
    assert abs(term) < D('1e-75')
    return value


def check(x, row):
    c = D(4)/5
    y = (1-x*x).sqrt()
    a = arctangent(x/y)
    assert y*c > x*D(3)/5
    # Construct the four meridian endpoints explicitly. Reverse the late pair
    # in the second calculation. Projecting onto the local tangent gives ±2x.
    early = ((x, y), (-x, y))
    late = [(c*u+D(3)*v/5, c*v-D(3)*u/5) for u, v in early]
    bad = []
    for sign in (1, -1):
        fixed = sum(((early[0][j]-early[1][j])-sign*(late[0][j]-late[1][j]))**2
                    for j in (0, 1))
        transported = ((1-sign)*2*x)**2
        bad.append((2*fixed-transported)/(y*y))
    arc = (4*a)**2
    residual = [n*arc-(16-n)*bad[0]-n*bad[1] for n in range(17)]
    assert min(map(abs, residual)) > D('1e-6')
    fail = [n for n, gap in enumerate(residual) if gap > 0]
    assert D(row[0]) == x
    assert row[1] == f'{(a*y/x)**2:.10f}'
    threshold = '-' if not fail else f'{bad[0]/(bad[0]+arc-bad[1]):.10f}'
    assert row[2] == threshold and list(map(int, row[3:])) == fail
    assert residual[8] < 0
    # Even in a locally passing case, equality to the prescribed endpoint fails.
    assert bad[1] < (4*x/y)**2


if __name__ == '__main__':
    rows = Path(__file__).with_name('transport-mask.txt').read_text().splitlines()
    with localcontext() as ctx:
        ctx.prec = 75
        for x, line in zip(('0.5', '0.6'), rows[1:], strict=True):
            check(D(x), line.split())
    # Two smaller midpoint rotations at the first opening.
    for c in (.85, .95):
        assert not inspect(asin(.5), acos(c))[2]
