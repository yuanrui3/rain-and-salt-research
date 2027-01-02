"""Complete joint assignments, including components without observed labels."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from unknown import sensitivity


def query(ids, a, b, labels, use=None):
    keys = tuple((k, str(i)) for i, k in enumerate(ids))
    rows = [tuple(zip(keys, seq, strict=True)) for seq in
            ((True,) * len(keys) if use is None else use, a, b, labels)]
    return sensitivity(rows[0], rows[1][::-1], rows[2], rows[3][::-1])


def reject(*rows):
    try:
        sensitivity(*rows)
    except ValueError:
        return
    raise AssertionError('accepted invalid records')


def check():
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    # Double probabilities to compute the oracle with integer squares.
    n = 0
    for z in product(range(3), repeat=6):
        a, b = (tuple(Q(t, 2) for t in seq) for seq in (z[:3], z[3:]))
        def delta(i, y):
            return (z[i]-2*y)**2 - (z[3+i]-2*y)**2
        for labels in product((0, 1, None), repeat=3):
            choices = [(0, 1) if t is None else (t,) for t in labels]
            vals = [Q(2*delta(0, x)+delta(1, y)+delta(2, w), 16)
                    for x, y, w in product(*choices)]
            _, point, lo, hi = query('abb', a, b, labels)
            assert (lo, hi) == (min(vals), max(vals))
            assert query('abb', b, a, labels)[2:] == (-hi, -lo)
            known = [delta(i, labels[i]) for i in (1, 2) if labels[i] is not None]
            expected = None if labels[0] is None or not known else (
                Q(delta(0, labels[0]), 8) + Q(sum(known), 8*len(known)))
            assert point == expected
            if a == b:
                assert lo == hi == 0
            n += 1
    assert n == 19683
    a, b = (1, 1, 0), (1, 0, Q(1, 4))
    example = query('aaa', a, b, (1, None, 0))
    assert example == ({'a': (3, 3, 2)}, -Q(1, 32), -Q(17, 48), Q(5, 16))
    assert query('aaa', a, b, (1, 0, 0))[1:] == (Q(5, 16),)*3
    weights = query('abbb', (0,)+(Q(3, 4),)*3, (1,)+(Q(1, 4),)*3, (0,)*4)
    assert weights[1:] == (-Q(1, 4),)*3 and (-1+3*Q(1, 2))/4 == Q(1, 8)
    assert query('ab', (0, None), (1, None), (0, 0), (True, False)) == (
        {'a': (1, 1, 1), 'b': (1, 0, 0)}, None, None, None)
    k = ('x', '1')
    ready, row = [(k, True)], [(k, 1)]
    reject(ready, [], [], row)
    reject(ready, row, row, [])
    reject(ready, row, row, [(('x', '2'), 1)])
    reject(ready, row*2, row, row)
    reject(ready*2, row, row, row)
    reject([(k, False)], row, row, row)
    for bad in (None, False, 0.5, -1, 2):
        reject(ready, [(k, bad)], row, row)
        if bad is not None:
            reject(ready, row, row, [(k, bad)])
    print('PASS', n, 'joint designs, illustrative bounds', example[1:])


if __name__ == '__main__':
    check()
