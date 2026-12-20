"""Exact comparison of integer and continuous two-zone film responses."""
from fractions import Fraction as Q
from itertools import product
from math import sqrt

import numpy as np

import reference as ref
from return_loss import inputs
from zone_box import extreme
from zone_check import enumerate_grid, vertices, check_pair

SCALE = 221 * 256**2
METHODS = ('masks', 'stamp_sum', 'both_sums', 'one_depth', 'two_depths')


def intervals(levels, cap=96):
    starts = sorted({0} | {int(x) for x in levels if 0 < x <= cap})
    return [(a, b, False) for a, b in zip(starts, starts[1:])] + [(starts[-1], cap, True)]


def cells(initial, zones):
    axes = [intervals(initial[:, group].ravel()) for group in zones]
    masks = {}
    for box in product(*axes):
        lower = tuple(a for a, b, closed in box)
        wet = initial > np.where(zones[0], *lower)
        key = tuple(bytes(row) for row in wet)
        assert key not in masks
        masks[key] = box
        counts = [tuple(int(row[z].sum()) for z in zones) for row in wet]
        effects = tuple(int((wet[0, z] ^ wet[1, z]).sum()) for z in zones)
        yield box, key, counts, effects


def sensors(initial, zones):
    def deepest(ids):
        return min(ids, key=lambda i: (-initial[1, i], ref.POINTS[i]))
    return [deepest(range(221))] + [deepest(np.flatnonzero(z)) for z in zones]


def probe(point, initial, lower, zones):
    return tuple(int(z[point] and initial[1, point] > h) for h, z in zip(lower, zones))


def fmt(pair):
    return ','.join(map(str, pair))


def status(box, delta):
    # A rank-one optimum fixes the direction up to sign. For rank zero
    # extreme() already sets irrelevant coordinates to zero.
    return ('limit' if any(not closed and abs(step) == b-a
                           for (a, b, closed), step in zip(box, delta, strict=True))
            else 'attained')


def witness(name, role, box, solution, fraction):
    score, delta = solution
    assert score > 0
    left = tuple(a + max(0, -d)*fraction for (a, _, _), d in zip(box, delta))
    right = tuple(a + max(0, d)*fraction for (a, _, _), d in zip(box, delta))
    for pos in (left, right):
        for x, (a, b, closed) in zip(pos, box, strict=True):
            assert a <= x and (x < b or (x == b and closed))
            if role == 'grid':
                assert Q(x).denominator == 1
    check_pair(name, left, right, score*fraction**2)
    print('pair', name, role, fmt(left), fmt(right), Q(score*fraction**2, SCALE))


def run():
    first = inputs()[0][0]
    zones = tuple(np.array([fn(x) for x, y in ref.POINTS]) for fn in (lambda x: x<=0, lambda x: x>0))
    probes = sensors(first, zones)
    grid = enumerate_grid(probes)
    print('sensors_cm', *(fmt(ref.POINTS[i]) for i in probes))
    outcomes = {name: {} for name in METHODS}
    boxes = {}
    for box, key, counts, effects in cells(first, zones):
        lower = tuple(a for a, _, _ in box)
        length = tuple(b-a for a, b, _ in box)
        steps = tuple(b-a-int(not closed) for a, b, closed in box)
        dimension = sum(d > 0 for d in length)
        boxes[box] = dimension
        oracle, number = grid.pop(key)
        assert number == (steps[0]+1)*(steps[1]+1)
        read = [probe(i, first, lower, zones) for i in probes]
        rows = [[], counts[1:], counts, read[:1], read[1:]]
        print('box', fmt(lower), fmt(length), fmt(steps), dimension, fmt(effects),
              fmt(counts[0]), fmt(counts[1]))
        for name, constraints in zip(METHODS, rows, strict=True):
            discrete = extreme(steps, effects, constraints, True)
            continuous = extreme(length, effects, constraints)
            assert discrete[0] == oracle[name] <= continuous[0]
            assert continuous[0] == vertices(length, effects, constraints)
            outcomes[name][box] = (discrete, continuous)
            print('cell', name, fmt(lower), discrete[0], continuous[0], status(box, continuous[1]))
    assert not grid
    print('boxes_by_dimension', *(list(boxes.values()).count(i) for i in range(3)))
    for name, results in outcomes.items():
        mismatch = sorted(b for b, (d, c) in results.items() if d[0] == 0 < c[0])
        print('grid_misses', name, len(mismatch))
        for i, role in enumerate(('grid', 'continuous')):
            by_dimension = [sum(boxes[b] == dim and r[i][0] > 0 for b, r in results.items())
                            for dim in range(3)]
            best = max(r[i][0] for r in results.values())
            square = Q(best, SCALE)
            attained = i == 0 or any(r[i][0] == best and status(b, r[i][1]) == 'attained'
                                     for b, r in results.items())
            print('bound', name, role, sum(by_dimension), *by_dimension, square,
                  f'{sqrt(square):.12e}', f'{sqrt(square)/2:.12e}', 'attained' if attained else 'limit')
            if best:
                box = min(b for b, r in results.items() if r[i][0] == best)
                witness(name, role, box, results[box][i], Q(1, i+1))
        if mismatch:
            b = mismatch[0]
            witness(name, 'missed', b, results[b][1], Q(1, 3))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
