"""Compute exact ambiguity from registered, displaced and differenced readings."""
from fractions import Fraction as Q
from itertools import product

from position_bounds import diameter
import reference

ERRORS = (Q(0), Q(1, 4), Q(1), Q(4))
CENTRES = range(-6, 7)
MODES = ('located', 'final', 'change', 'levels', 'moved')
SHIFTS = (-1, 0, 1)
PAIRS = (('change', 'final'), ('levels', 'change'), ('levels', 'final'),
         ('moved', 'change'), ('moved', 'final'), ('located', 'final'))


def patch(x):
    points = [(a, b) for a, b in reference.POINTS if abs(a-x) <= 1 and abs(b-3) <= 1]
    assert len(points) == 9
    start = sum(Q(reference.thickness(a, b, 8, True))*256 for a, b in points)/9
    p = Q(sum(a <= 0 for a, _ in points), 9)
    return start, start - 9*(1-p), 9-17*p


def reports(x, e, mode):
    if mode == 'located':
        offsets = [(0, 0)]
    elif mode == 'moved':
        offsets = list(product(SHIFTS, repeat=2))
    else:
        offsets = [(s, s) for s in SHIFTS]
    rows = []
    for i, j in offsets:
        start = patch(x+i)[0]
        _, end, slope = patch(x+j)
        if mode in ('final', 'located'):
            row = [(end, slope, e)]
        elif mode in ('change', 'moved'):
            row = [(start-end, -slope, 2*e)]
        elif mode == 'levels':
            row = [(start, 0, e), (end, slope, e)]
        else:
            raise ValueError('unknown measurement')
        rows.append(row)
    return offsets, rows


def run():
    sizes = {}
    for e, x, mode in product(ERRORS, CENTRES, MODES):
        shifts, rows = reports(x, e, mode)
        d, i, j, t, u, values = diameter(rows)
        sizes[e, x, mode] = d
        print('case', e, x, mode, d, *shifts[i], *shifts[j], t, u, *values)

    for x, mode in product(CENTRES, MODES):
        seq = [sizes[e, x, mode] for e in ERRORS]
        assert seq == sorted(seq)
    for e in ERRORS:
        for a, b in PAIRS:
            gaps = [sizes[e, x, a]-sizes[e, x, b] for x in CENTRES]
            if a in ('levels', 'located'):
                assert max(gaps) <= 0
            if a == 'moved':
                assert min(gaps) >= 0
            print('counts', e, a, b, sum(v < 0 for v in gaps), gaps.count(0),
                  sum(v > 0 for v in gaps))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
