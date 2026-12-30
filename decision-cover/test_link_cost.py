"""How costly is it to reconcile a claimed shared-trip difference?"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product

EDGES = tuple(combinations(range(4), 2))
TARGETS = tuple(product(range(3), range(3), (-1, 0, 1)))


def direct(labels, target):
    # Fix x first. The two margins and difference then determine all other bits.
    a, b, d = target
    costs = []
    for x in (0, 1):
        y = x + d
        bits = x, y, a-x, b-y
        if min(bits) < 0 or max(bits) > 1:
            continue
        broken = [k for (i, j), k in zip(EDGES, labels, strict=True)
                  if k and bits[i] != bits[j]]
        costs.append((len(broken), len(set(broken))))
    return tuple(map(min, zip(*costs))) if costs else None


@lru_cache(None)
def compatible(edges):
    # Contract equal variables. Each component contributes either its
    # entire vector of counts and signed differences, or the zero vector.
    components = [{i} for i in range(4)]
    for i, j in edges:
        group = next(c for c in components if i in c)
        other = next(c for c in components if j in c)
        if group is not other:
            components.remove(other)
            group.update(other)
    feasible = {(0, 0, 0)}
    for c in components:
        left = len({0, 2} & c)
        right = len({1, 3} & c)
        delta = (1 in c) - (0 in c)
        feasible |= {(a+left, b+right, d+delta) for a, b, d in feasible}
    return feasible


def min_removals(labels, grouped):
    units = {edge: label if grouped else edge
             for edge, label in zip(EDGES, labels, strict=True) if label}
    names = sorted(set(units.values()))
    best = {}
    for n in range(len(names)+1):
        for cut in combinations(names, n):
            remaining = tuple(e for e, k in units.items() if k not in cut)
            for t in compatible(remaining):
                best.setdefault(t, n)
    return best


def check():
    counts = Counter()
    for labels in product(range(3), repeat=6):
        separate = min_removals(labels, False)
        grouped = min_removals(labels, True)
        assert separate.keys() == grouped.keys()
        # Swap planner identities in the order xy, xu, xv, yu, yv, uv.
        swapped = tuple(labels[i] for i in (0, 4, 3, 2, 1, 5))
        for a, b, d in TARGETS:
            key = a, b, d
            result = direct(labels, key)
            assert result == direct(swapped, (b, a, -d))
            if result is None:
                assert key not in separate
                counts['impossible'] += 1
                continue
            links, groups = result
            assert (links, groups) == (separate[key], grouped[key])
            assert (groups == 0) == (links == 0)
            assert 0 <= links-groups <= 3
            counts['positive' if links else 'zero'] += 1
            counts['saving'] += groups < links
    assert counts == dict(impossible=8748, zero=1719, positive=9216, saving=5724)
    tie = 1, 1, 0
    assert direct((0, 0, 1, 1, 0, 0), tie) == (2, 1)
    assert direct((0, 0, 1, 2, 0, 0), tie) == (2, 2)
    assert direct((0, 1, 1, 1, 1, 0), tie) == (4, 1)
    assert direct((1, 0, 0, 1, 0, 1), (0, 2, 1)) == (3, 1)
    assert direct((1,)*6, (0, 2, 1)) == (4, 1)


if __name__ == '__main__':
    check()
    print('PASS 729 equality designs and 27 targets each')
