"""Compare endpoint enumeration with a scan over threshold positions.

Two actions have two equally weighted branches each. Costs count changed
branch indicators in quarter-probability units. A branch hit costs two.
"""
from itertools import product

assert __debug__
ALL = 15
positions = list(product(range(5), repeat=4))


def decision(mask):
    # An action must hit on both branches to beat staying home.
    return 1 if mask & 3 == 3 else 2 if mask & 12 == 12 else 0


def subsets(mask):
    return [s for s in range(16) if s & mask == s]


def scan(old, discrete):
    # Any initial pending hits come from endpoint zero. On open cells
    # the same endpoint may be deferred and counted as unused at the end.
    length = 4 if discrete else 3
    states = {(ALL ^ s, s, 0): 0 for s in (range(16) if discrete else [0])}
    for i in range(length):
        source = sum(1 << j for j, x in enumerate(old)
                     if x == i + 1 or (discrete and x == i))
        after = {}
        for (free, pending, cost), changed in states.items():
            # The final endpoint is compulsory for unused discrete branches.
            choices = [free] if discrete and i == 3 else subsets(free)
            for begin in choices:
                active = pending | begin
                total = cost + 2 * bin(source ^ active).count('1')
                key = (free ^ begin, begin if discrete else 0, total)
                score = changed + (decision(active) != decision(source))
                after[key] = max(after.get(key, -1), score)
        states = after
    return [max(score for (*_, cost), score in states.items() if cost <= b)
            for b in range(8 * length + 1)]


def row(z, k):
    hits = tuple(2 * x - 2 <= k <= 2 * x for x in z)
    scores = 1, sum(hits[:2]), sum(hits[2:])
    return hits, scores.index(max(scores))


def direct(source, table):
    best = [0] * (8 * len(source) + 1)
    for target in table:
        cost = changed = 0
        for (a, i), (b, j) in zip(source, target):
            cost += 2 * sum(x != y for x, y in zip(a, b))
            changed += i != j
        best[cost] = max(best[cost], changed)
    for i in range(1, len(best)):
        best[i] = max(best[i], best[i - 1])
    return best


def main():
    for discrete, witness in [(True, (0, 0, 1, 3)), (False, (1, 2, 1, 3))]:
        starts = (0, 2, 4, 6) if discrete else (1, 3, 5)
        table = [tuple(row(z, k) for k in starts) for z in positions]
        count = 0
        for z, source in zip(positions, table):
            frontier = scan(z, discrete)
            assert frontier == direct(source, table)
            if z == witness:
                assert frontier[6] == 1
            count += len(frontier)
        assert count == (20625 if discrete else 15625)
        print('discrete' if discrete else 'continuous', count)


if __name__ == '__main__':
    main()
