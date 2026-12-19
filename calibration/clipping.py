"""Ideal linear sensor and exact feasibility checks. See Clipping.md."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import inf, isfinite


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def observe(z, exposures):
    return tuple(tuple(min(12, e*x) for e in exposures) for x in z)


def decode(readings, exposures):
    if not readings or len(readings) != len(exposures):
        raise ValueError('missing readings')
    low, high = F(0), inf
    for y, e in zip(readings, exposures):
        if not (0 <= y <= 12 and e > 0):
            raise ValueError('reading outside domain')
        low = max(low, F(y)/e)
        if y < 12:
            high = min(high, F(y)/e)
    if low > high:
        raise ValueError('incompatible exposures')
    return low, high


def subtract(a, b):
    return a[0]-b[1], a[1]-b[0]


def normalize(interval):
    lo, hi = interval
    return min(lo/8, lo/12), max(hi/8, hi/12)


def bounds(boxes, shared):
    def pair(on, off):
        if shared:
            return normalize(subtract(on, off))
        return subtract(normalize(on), normalize(off))
    return subtract(pair(*boxes[:2]), pair(*boxes[2:]))


def oracle(records, exposures, shared):
    # Reconstruct feasible finite corners by forward projection. A sensor
    # with only saturated readings also has a free positive ray.
    corner, rays = [], []
    for i, yy in enumerate(records):
        possible = {F(y)/e for y, e in zip(yy, exposures)}
        valid = [v for v in possible if observe([v], exposures)[0] == yy]
        require(bool(valid), 'no feasible endpoint')
        corner.append(min(valid))
        if all(y == 12 for y in yy):
            rays.append(i)
    values = []
    for panels in product((8, 12), repeat=2 if shared else 4):
        a, b, c, d = [x/panels[i//2 if shared else i] for i, x in enumerate(corner)]
        values.append((a+d)-(b+c))
    low = -inf if set(rays) & {1, 2} else min(values)
    high = inf if set(rays) & {0, 3} else max(values)
    return low, high


def label(pair):
    lo, hi = pair
    if lo > 0:
        return 'positive'
    if hi < 0:
        return 'negative'
    return 'zero' if lo == hi == 0 else 'unresolved'


def contains(outer, inner):
    return outer[0] <= inner[0] <= inner[1] <= outer[1]


def run():
    main = (F(1),)
    both = (F(1), F(1, 2))
    for bad in [(12, 5), (10, 6), (8, 12)]:
        try:
            decode(bad, both)
        except ValueError:
            continue
        raise AssertionError('accepted contradictory readings')
    stats = {main: Counter(), both: Counter()}
    naive = Counter()
    for z in product((0, 4, 8, 12, 16, 24), repeat=4):
        truth = F(z[0]-z[1]-z[2]+z[3], 10)
        previous = (-inf, inf)
        for exposures in (main, both):
            readings = observe(z, exposures)
            boxes = [decode(y, exposures) for y in readings]
            for shared in (False, True):
                pair = bounds(boxes, shared)
                require(pair == oracle(readings, exposures, shared), 'endpoint check')
                require(contains(pair, (truth, truth)), 'excluded truth')
                require(bounds(boxes[2:]+boxes[:2], shared) == (-pair[1], -pair[0]),
                        'history swap')
            full, relaxed = bounds(boxes, True), bounds(boxes, False)
            require(contains(previous, full), 'bracket widened bounds')
            require(contains(relaxed, full), 'relaxation removed feasible points')
            previous = full
            count = stats[exposures]
            count[label(full)] += 1
            count['finite'] += all(map(isfinite, full))
            if label(full) in ('positive', 'negative') and label(relaxed) == 'unresolved':
                count['lost'] += 1
            if exposures == main:
                a, b, c, d = (r[0] for r in readings)
                guess = F(a-b-c+d, 10)
                if guess*truth < 0:
                    naive['reversed'] += 1
                elif guess and not truth:
                    naive['spurious'] += 1
                elif truth and not guess:
                    naive['missed'] += 1
                else:
                    naive['correct'] += 1
    print('design positive negative zero unresolved finite lost')
    for name, count in zip(('main', 'both'), stats.values()):
        keys = ('positive', 'negative', 'zero', 'unresolved')
        require(sum(count[k] for k in keys) == 6**4, 'case count')
        print(name, *(count[k] for k in (*keys, 'finite', 'lost')))
    require(sum(naive.values()) == 6**4, 'naive count')
    print('naive', *(k+' '+str(naive[k]) for k in ('reversed', 'spurious', 'missed', 'correct')))


if __name__ == '__main__':
    run()
