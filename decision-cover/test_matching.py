"""Compare assignment costs with independently enumerated outcome sets."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product

assert __debug__


def edge(old, cell):
    needed = len(old) // 2 + 1 - old.count(cell)
    return needed + max(0, needed - old.count(-1))


def table(n, k):
    """Map each old multiset to attainable winning sets and minimum costs."""
    def mask(z):
        return sum(1 << (i * k + c) for i, c in enumerate(z) if c >= 0)

    grid = range(-1, k)  # -1 misses every cell
    prepared = [(mask(z), sum(1 << c for c in range(k) if z.count(c) * 2 > n))
                for z in product(grid, repeat=n)]
    allowed = {}
    for old in combinations_with_replacement(grid, n):
        if any(old.count(c) * 2 > n for c in range(k)):
            continue
        opt = {}
        initial = mask(old)
        for bits, wins in prepared:
            cost = bin(initial ^ bits).count('1')
            opt[wins] = min(cost, opt.get(wins, cost))
        assert opt == {0: 0, **{1 << c: edge(old, c) for c in range(k)}}
        allowed[old] = opt
    return allowed


def by_union(tables):
    feasible = {0: 0}
    for options in tables:
        after = {}
        for (a, x), (b, y) in product(feasible.items(), options.items()):
            after[a | b] = min(after.get(a | b, x + y), x + y)
        feasible = after
    return [max(bin(m).count('1') for m, c in feasible.items() if c <= budget)
            for budget in range(19)]


def compare(supports):
    counts = Counter()
    for old in product(supports, repeat=3):
        costs = [[edge(t, c) for c in range(3)] for t in old]
        required = [min(sum(costs[i][j] for i, j in zip(rows, cols))
                        for rows in combinations(range(3), h)
                        for cols in permutations(range(3), h)) for h in range(4)]
        cheap = sorted(map(min, zip(*costs)))
        for budget, actual in enumerate(by_union([supports[o] for o in old])):
            assert actual == max(i for i, x in enumerate(required) if x <= budget)
            upper = max(h for h in range(4) if sum(cheap[:h]) <= budget)
            assert upper >= actual
            counts[upper - actual] += 1
    assert counts == {0: 9575, 1: 153}
    print('three labelled actions', sum(counts.values()), counts)


if __name__ == '__main__':
    supports = assignments = 0
    for n, k in product(range(2, 6), range(2, 5)):
        T = table(n, k)
        supports += len(T)
        assignments += len(T) * (k + 1) ** n
        if n == k == 3:
            compare(T)
    assert (supports, assignments) == (232, 275846)
    print(supports, assignments)
