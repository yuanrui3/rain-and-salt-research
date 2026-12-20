"""All-optima check for a binary space-time cut. No observation files."""
from itertools import product


def optimum(costs, internal, crossing, boundary):
    best = None
    solutions = []
    for x in product((0, 1), repeat=len(costs)):
        value = sum(c * b for c, b in zip(costs, x))
        value += sum(w * (x[i] != x[j]) for i, j, w in internal)
        value += sum(w * (x[i] != boundary[k]) for i, k, w in crossing)
        if best is None or value < best:
            best, solutions = value, [x]
        elif value == best:
            solutions.append(x)
    return solutions


def extremes(costs, internal, crossing, size):
    if any(w < 0 for _, _, w in (*internal, *crossing)):
        raise ValueError('attractive edges required')
    low = min(optimum(costs, internal, crossing, (0,) * size))
    high = max(optimum(costs, internal, crossing, (1,) * size))
    return low, high


def audit():
    # Two sites at two earlier times. A third time supplies the boundary.
    inside = [(0, 1, 1), (2, 3, 1), (0, 2, 2), (1, 3, 2)]
    fixed = ties_only = forced_change = 0
    for costs in product((-1, 0, 1), repeat=4):
        for u, v in product((0, 1, 2), repeat=2):
            edges = [(2, 0, u), (3, 1, v)]
            low, high = extremes(costs, inside, edges, 2)
            # Independent bit-mask scoring, retaining every minimum at each boundary.
            possible = []
            for p, q in product(range(2), repeat=2):
                scores = []
                for mask in range(16):
                    a, b, c, d = [(mask >> k) & 1 for k in range(4)]
                    data = a*costs[0] + b*costs[1] + c*costs[2] + d*costs[3]
                    space = abs(a-b) + abs(c-d)
                    time = 2*(abs(a-c) + abs(b-d)) + u*abs(c-p) + v*abs(d-q)
                    scores.append(data + space + time)
                best = min(scores)
                winners = [m for m, s in enumerate(scores) if s == best]
                possible.append([{(m >> k) & 1 for m in winners} for k in range(4)])
            for k in range(4):
                sets = [row[k] for row in possible]
                assert low[k] == min(map(min, sets)) and high[k] == max(map(max, sets))
                if low[k] == high[k]:
                    fixed += 1
                elif {0} in sets and {1} in sets:
                    forced_change += 1
                else:
                    ties_only += 1
    assert fixed + ties_only + forced_change == 2916
    assert min(fixed, ties_only, forced_change) > 0
    assert (fixed, forced_change, ties_only) == (624, 1616, 676)
    print('fixed', fixed, 'forced_change', forced_change, 'ambiguous', ties_only)


def controls():
    # No changes in raw prefix. Only the last, clamped bit changes.
    assert extremes([1], [], [(0, 0, 2)], 1) == ((0,), (1,))
    assert optimum([1], [], [(0, 0, 1)], [1]) == [(0,), (1,)]
    # Heights on the two sides of a one-step finite difference.
    inside = [(0, 1, 1)]
    edges = [(0, 0, 2), (1, 1, 2)]
    heights = [optimum([0, 0], inside, edges, bits)
               for bits in product(range(2), repeat=2)]
    assert heights == [[(0, 0)], [(0, 1)], [(1, 0)], [(1, 1)]]
    assert [r-l for [(l,r)] in heights] == [0, 1, -1, 0]
    # A negative crossing edge defeats the conclusion from two uniform boundaries.
    mixed = [(0, 0, 2), (0, 1, -2)]
    assert [optimum([1], [], mixed, b) for b in ((0,0), (1,1), (1,0))] == [
        [(0,)], [(0,)], [(1,)]]
    try:
        extremes([1], [], mixed, 2)
    except ValueError:
        return
    raise AssertionError('accepted a repulsive edge')


if __name__ == '__main__':
    controls()
    audit()
