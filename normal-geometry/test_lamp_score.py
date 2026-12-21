"""Test weighting, signs and precision handling with invented directions."""
from decimal import Decimal as D, localcontext
import numpy as np
from lamp_score import evaluate, reduce_rows, nonnegative, decision
from lamp_decimal import bisectors, projection, interaction
from lamp_bounds import bounds, validate


def caps():
    rng = np.random.default_rng(305)
    rows = rng.normal(size=(48, 4, 3))
    rows[..., 2] = np.abs(rows[..., 2])+.001
    rows /= np.linalg.norm(rows, axis=-1, keepdims=True)
    rows[0, 0] = rows[0, 1]
    rows[0, 2] = rows[0, 3]
    rows[1, 0] = rows[1, 2]
    rows[1, 1] = rows[1, 3]
    values = [float(interaction(r, projection, 52)[0]) for r in rows]
    validate(rows, values)
    lo, hi = bounds(rows)
    assert all(lo[:2] == 0) and all(hi[:2] == 0)
    for altered in (lo-1e-9, hi+1e-9):
        try:
            validate(rows, altered)
        except ArithmeticError:
            continue
        raise AssertionError('invalid moments accepted')


def checks():
    log = []
    p = np.array([[.6, .48, .64], [-.6, .48, .64],
                  [.6, -.48, .64], [-.6, -.48, .64]])
    data = np.zeros((31, 4, 16, 3))
    data[..., 2] = 1.
    data[30, :, 15] = p
    for method in (projection, bisectors):
        rows = evaluate(data, method, ('toy',), log)
        assert reduce_rows(rows, 'omit30') == (0, 0, 0)
        a, b, c = reduce_rows(rows, 'all')
        assert a == b == 0 and f'{c*c*31*16:.6f}' == '0.084560'
        swapped = evaluate(data[:, [1, 0, 3, 2]], method, ('swap',), log)
        assert swapped == rows
    # Exactly one wet-first direction changes, by a chord of length sqrt(.8).
    data[30, :, 15] = [0., 0., 1.]
    data[0, 0, 0] = [.8, 0., .6]
    a, b, _ = reduce_rows(evaluate(data, projection, ('single',), log), 'all')
    assert abs(31*16*a*a-D('.8')) < D('1e-15')
    assert abs(a*a-3*b*b) < D('1e-48')
    assert not log
    assert nonnegative(-D('1e-30'), ('neg',), log) == 0
    assert log == [(('neg',), -D('1e-30'))]
    try:
        nonnegative(-D('1.01e-30'), ('bad',), log)
    except ArithmeticError:
        pass
    else:
        raise AssertionError('accepted excessive negative')
    assert [decision(D(i)*D('1e-10')) for i in range(-2, 3)] == [
        'decrease', 'tie', 'tie', 'tie', 'increase']


if __name__ == '__main__':
    with localcontext() as ctx:
        ctx.prec = 52
        caps()
        checks()
    print('PASS cell swaps, site weights, omission, roundoff and decision boundaries')
