"""Independent integer replay. Interpolate paired losses at integer translations."""
from itertools import product
from math import ldexp
from pathlib import Path

import numpy as np

from measure import originals, compare

N = 1048576
UNIT = 2**160


def integers(field):
    def exact(x):
        large = ldexp(float(x), 160)
        assert large.is_integer()
        return int(large)
    return np.array([exact(x) for x in field.flat], dtype=object).reshape(field.shape)


def loss_grids(a, b, ref):
    p, q, r = map(integers, (a, b, ref))
    p = p[1,1:-1,1:-1]-p[0,1:-1,1:-1]
    q = q[1,1:-1,1:-1]-q[0,1:-1,1:-1]
    def crop(branch, i, j):
        return r[branch, i:i+15, j:j+11]
    def score(hit, miss):
        predicted = hit-miss
        return ((p-predicted)**2-(q-predicted)**2).sum(axis=-1)
    origin = score(crop(1,1,1), crop(0,1,1))
    # Fix the other branch at its unshifted position. The mixed term
    # drops out of the difference of the two squared distances.
    grids = []
    for i,j in product(range(3), repeat=2):
        first = score(crop(1,i,j), crop(0,1,1))
        other = score(crop(1,1,1), crop(0,i,j))
        np.testing.assert_array_equal(first+other-origin, score(crop(1,i,j),crop(0,i,j)))
        grids.append([first, other-origin])
    return np.array(grids, dtype=object).reshape(3, 3, 2, 165)


def interval(grids, index, mode):
    # Rows select the low endpoint, centre or high endpoint of the
    # displacement interval along one axis, in units of 1/N.
    t = np.array([[index,N-index,0],[0,N,0],[0,N-index,index]], dtype=object)
    samples = (np.kron(t,t) @ grids.reshape(9,-1)).reshape(9,2,165)
    if mode != 'local':
        samples = samples.sum(axis=2, keepdims=True)
    if mode == 'common':
        samples = samples.sum(axis=1, keepdims=True)
    return tuple(int(extreme(samples,axis=0).sum()) for extreme in (np.min, np.max))


def decision(lo, hi):
    if lo > 0:
        return 'second'
    if hi < 0:
        return 'first'
    if lo < 0 < hi:
        return 'both_signs'
    return 'tie' if lo == hi else 'touches_zero'


def audit(text):
    rows = text.splitlines()
    assert len(rows) == 91
    table = compare.trial.fit(*compare.trial.training())
    denominator = 165*(N*UNIT)**2
    count = 0
    pairs = [('neural','omitted'), ('table','omitted'), ('neural','table')]
    lines = iter(rows[1:])
    for time in (2, 8, 12, 14, 16):
        data = originals(time, table)
        for (label, sl), (p, q) in product((('rough',slice(3,4)), ('normal',slice(3))), pairs):
            grid = loss_grids(*(data[x][...,sl] for x in (p, q, 'target')))
            last = None
            for mode in ('common', 'separate', 'local'):
                fields = next(lines).split()
                assert len(fields) == 15 and fields[:5] == [str(time), label, p, q, mode]
                before = None
                for start, shift in zip((6,9,12), (0,N//4,N)):
                    low, high = interval(grid, shift, mode)
                    assert fields[start+2] == decision(low, high)
                    assert fields[start:start+2] == [f'{x/denominator:.12e}' for x in (low,high)]
                    if before is not None:
                        assert low <= before[0] <= before[1] <= high
                    before = low, high
                limit = fields[5]
                if limit == 'tie':
                    assert fields[8] == 'tie'
                    right = 0
                elif limit == 'through_one':
                    assert fields[8] == fields[14] and fields[8] in ('first','second')
                    right = N+1
                else:
                    left, right = map(int, limit.split(':'))
                    assert 0 <= left < right <= N and left+1 == right
                    assert decision(*interval(grid, left, mode)) == fields[8]
                    assert fields[8] in ('first', 'second')
                    assert decision(*interval(grid, right, mode)) not in ('first', 'second')
                    count += 1
                if last is not None:
                    assert right <= last
                last = right
    print('PASS 270 exact intervals and both endpoints of', count, 'finite brackets')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit(Path(__file__).with_name('results.txt').read_text(encoding='ascii'))
