"""End-to-end checks on constructed field pairs only."""
from contextlib import redirect_stdout
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from io import StringIO
import numpy as np

from fixed_disk import value
from fixed_matrix import MARGIN, OutsideCap, U, matrix, normalize, scatter, truncate
from fixed_score import compare, check_matrix, check_witness, number
from fixed_audit import audit, validate
from fixed_table import table


def invented():
    base = np.zeros((2, 4, 16, 3))
    base[..., 2] = 1.
    # Equal response magnitudes, one along x and the other along y.
    low, high = base.copy(), base.copy()
    low[0, 0, 0] = [.6, 0, .8]
    low[0, 1, 0] = [-.6, 0, .8]
    high[0, 0, 0] = [0, .6, .8]
    high[0, 1, 0] = [0, -.6, .8]
    return low, high


def run():
    lower = F(6, 5)**2*F(2, 5)**2*F(13, 5)/6
    upper = F(40, 101)**2/3
    assert upper < F(53, 1000) < lower == F(9984, 100000)
    m = (-F(6, 5)**2, 0, F(40, 101)**2, 0, 0, 0)
    assert value(m, (0, F(1, 2))) > 0 > value(m, (F(1, 2), 0))
    assert set(validate([m, m])[1]) == {-1, 1}
    demo_low, demo_high = invented()
    demo_high[0, 0, 0] = [0, 20/101, 99/101]
    demo_high[0, 1, 0] = [0, -20/101, 99/101]
    demo = [matrix(scatter(x), [0]) for x in (demo_low, demo_high)]
    gap = tuple(b-a for a, b in zip(*demo))
    assert all(abs(16*v-t) < F(1, 10**15) for v, t in zip(gap, m))
    for sign, p in [(1, (F(0), F(1, 2))), (-1, (F(1, 2), F(0)))]:
        check_witness((demo_low, demo_high), [0], p, gap, sign)
    low, high = invented()
    raw = [(low, low.copy()), (high, high.copy())]
    sums = [[scatter(field) for field in arm] for arm in raw]
    ids = [0, 1]
    bound = [D('1.2')/D(32).sqrt()]*2
    output = StringIO()
    with redirect_stdout(output):
        compare(raw, sums, ids, bound, 1)
    assert 'decision mixed opposes_mean yes' in output.getvalue()
    assert output.getvalue().count('witness ') == 2
    broken = list(matrix(sums[0][0], ids))
    broken[1] += F(1, 10**15)
    try:
        check_matrix(low, ids, broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('accepted a changed mixed coefficient')
    example = output.getvalue().splitlines()
    lines = []
    for frost in ('byte', 'continuous'):
        for group in ('all', 'omit30'):
            sign = -1 if (frost, group) == ('continuous', 'omit30') else 1
            lines.append(f"case {frost} {group} {164 if group == 'all' else 163} {sign}")
            lines.extend(example)
    assert audit(lines) == 4
    summary, examples = table(lines)
    assert len(examples) == 8 and all('mixed | yes' in row for row in summary)
    bad = list(lines)
    bad[2] = bad[2].rsplit(' ', 1)[0]+' 0'
    try:
        audit(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError('changed proof effort accepted')
    for sign in (1, -1):
        tilted = tuple(sign*x for x in (1, -1, 1, 0, 0, F(1, 100)))
        proof, _, trace = validate([tilted]*2)
        assert proof == sign and max(n for _, _, n in trace) > 4
    with redirect_stdout(output):
        compare(raw, sums, [1], [D(0), D(0)], -1)
    assert 'decision unresolved opposes_mean unresolved' in output.getvalue()
    gap = tuple(b-a for a, b in zip(matrix(sums[0][0], ids), matrix(sums[1][0], ids)))
    for sign, p in [(1, (F(0), F(1))), (-1, (F(1), F(0)))]:
        a, b, expect = check_witness([low, high], ids, p, gap, sign)
        assert abs(expect-sign*D('.0225')) < D('1e-16')
        assert abs(b-a-expect) < number(MARGIN)/2
    assert value(gap, (0, 0)) == 0
    for bad in ((1, 0, 1), (1, 1, 1), (0, 0, -1), (0, 0, 0)):
        low[0, 0, 0] = bad
        rows = scatter(low)
        assert matrix(rows, [1]) == (0,)*6
        try:
            matrix(rows, ids)
        except OutsideCap:
            continue
        raise AssertionError('accepted failing cap')
    rng = np.random.default_rng(941)
    for x, y in rng.uniform(-.5, .5, (200, 2)):
        v = (x, y, 1.)
        coded = truncate(v)
        assert coded == truncate(tuple(8*a for a in v))
        actual = normalize(v)
        assert all(abs(D(t)/U-w) < 1/D(U) for t, w in zip(coded, actual))
        assert sum(t*t for t in coded) <= U*U
    print('PASS opposing directions, exact cancellation, failing caps and 200 normalization checks')


if __name__ == '__main__':
    with localcontext() as ctx:
        ctx.prec = 52
        run()
