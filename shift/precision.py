"""Reference substitution and a worst-case numerical bound for paired contact."""
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

import audit
from direct import direct
from geometry import Bounds, GRID, MODES, SITES, preference
from measure import CHANNELS, PAIRS, RADII, TIMES, compare, decisions, originals

EPS = Q(1, 10**12)


def exact(x):
    return Q.from_float(float(x))


def max_difference(a, b):
    assert a.shape == b.shape
    return max(abs(exact(x)-exact(y)) for x, y in zip(a.flat, b.flat, strict=True))


def allowance(a, b, epsilon=EPS):
    """The dot product uses all components, the mean divides only by sites."""
    assert a.shape == b.shape and epsilon >= 0
    def interior(v):
        return v[:, 1:-1, 1:-1]
    (a0, a1), (b0, b1) = interior(a), interior(b)
    assert a0.shape[:2] == (15, 11) and a0.shape[2] in (1, 3)
    absolute = sum(abs((exact(y)-exact(x))-(exact(v)-exact(u)))
                   for x, y, u, v in zip(a0.flat, a1.flat, b0.flat, b1.flat, strict=True))
    return 4*epsilon*absolute/SITES


def certify(pair, margin):
    lo, hi = pair
    assert lo <= hi and margin >= 0
    if hi < -margin:
        return 'first'
    if lo > margin:
        return 'second'
    if lo < -margin and hi > margin:
        return 'both_signs'
    if lo == hi == margin == 0:
        return 'tie'
    return 'unresolved'


def indices(limit):
    if limit in ('tie', 'through_one'):
        return ()
    left, right = map(int, limit.split(':'))
    assert 0 <= left < right <= GRID and left+1 == right
    return left, right


def certified_limit(values, limit, margin):
    initial = certify(values[0], margin)
    if limit == 'tie':
        return initial == 'tie'
    if initial not in ('first', 'second'):
        return False
    if limit == 'through_one':
        return certify(values[GRID], margin) == initial
    left, right = indices(limit)
    lo, hi = values[right]
    return certify(values[left], margin) == initial and lo+margin <= 0 <= hi-margin


def replay(fields, mode, points):
    """Check interval endpoints with independent loss grids and direct sampling."""
    model = Bounds(*fields)
    grid = audit.loss_grids(*fields)
    assert GRID == audit.N
    den = SITES*(audit.N*audit.UNIT)**2
    result = {}
    for index in sorted(points):
        bounds = tuple(Q(x, model.denominator) for x in model.integers(mode, index))
        assert bounds == tuple(Q(x, den) for x in audit.interval(grid, index, mode))
        measured = direct(*fields, index/GRID)[mode]
        np.testing.assert_allclose([float(x) for x in bounds], measured, atol=1e-12, rtol=0)
        result[index] = bounds
    return result


def paired(old, new, margin, mode, original, alternate):
    points = set(RADII).union(indices(original), indices(alternate))
    a, b = [replay(f, mode, points) for f in (old, new)]
    worst = max(abs(x-y) for i in points for x, y in zip(a[i], b[i], strict=True))
    assert worst <= margin
    # At zero error the exact brackets must be recovered for each implementation.
    assert certified_limit(a, original, 0) and certified_limit(b, alternate, 0)
    safe = certified_limit(a, original, margin)
    assert not safe or original == alternate
    differences = [0, 0, 0]
    certificates = []
    for i in RADII:
        guarantee = certify(a[i], margin)
        if guarantee != 'unresolved':
            assert guarantee == preference(*a[i]) == preference(*b[i])
        certificates.append(guarantee)
        for x, y in zip(a[i], b[i], strict=True):
            differences[0] += x != y
            differences[1] += (x > 0)-(x < 0) != (y > 0)-(y < 0)
            differences[2] += f'{float(x):.12e}' != f'{float(y):.12e}'
    return [original, alternate, 'yes' if safe else 'unresolved', *certificates,
            *map(str, differences), f'{float(worst):.12e}']


def references(t, data, table):
    states, target = compare.matched(t)
    np.testing.assert_array_equal(target, data['target'].reshape(target.shape))
    for name in ('neural','table','omitted'):
        out = compare.render(states, name, table)
        np.testing.assert_array_equal(out, data[name].reshape(target.shape))
    f = compare.f
    vector = np.stack([f.evaluate(f.UV, z, 100, z > 0, mode='reference') for z in states])
    assert vector.shape == target.shape
    return vector.reshape(data['target'].shape)


def report():
    base = Path(__file__).with_name('results.txt').read_text(encoding='ascii').splitlines()
    assert len(base) == 91
    table = compare.trial.fit(*compare.trial.training())
    rows = ['s channel first second mode scalar_limit vector_limit limit_certified '
            'cert0 cert25 cert100 exact_changes sign_changes print_changes '
            'max_endpoint_change max_component_error allowance']
    for t in TIMES:
        data = originals(t, table)
        target = references(t, data, table)
        for channel, sl in CHANNELS:
            error = max_difference(data['target'][..., sl], target[..., sl])
            assert error <= EPS
            for first, second in PAIRS:
                old = tuple(data[name][..., sl] for name in (first, second, 'target'))
                new = (*old[:2], target[..., sl])
                margin = allowance(*old[:2])
                for before, after in zip(decisions(old, t), decisions(new, t), strict=True):
                    mode = before[0]
                    assert after[0] == mode and mode in MODES
                    header = [str(t), channel, first, second]
                    assert base[len(rows)].split() == header+before
                    outcome = paired(old, new, margin, mode, before[1], after[1])
                    rows.append(' '.join([*header, mode, *outcome, f'{float(error):.12e}',
                                          f'{float(margin):.12e}']))
    assert len(rows) == 91
    return '\n'.join(rows)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report(), end='')
