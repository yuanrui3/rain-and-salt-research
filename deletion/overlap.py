"""Overlap checks using invented sets only when run as a script."""
from collections import Counter, defaultdict
from itertools import product


def limits(n, a, b):
    if not all(type(t) is int for t in (n, a, b)) or not (0 <= a <= n and 0 <= b <= n):
        raise ValueError("invalid counts")
    return max(0, a+b-n), min(a, b)


def table(individual, failed):
    """Rows are example then other. Columns are failed then retained."""
    n = len(individual)
    if len(failed) != n or any(type(t) is not bool for rows in (individual, failed) for t in rows):
        raise ValueError("expected two aligned sequences of booleans")
    a = {i for i, value in enumerate(individual) if value}
    b = {i for i, value in enumerate(failed) if value}
    joint = sorted(a & b)
    counts = (len(joint), len(a-b), len(b-a), n-len(a | b))
    direct = Counter(zip(individual, failed, strict=True))
    assert counts == tuple(direct[key] for key in product((True, False), repeat=2))
    bounds = limits(n, len(a), len(b))
    assert bounds[0] <= len(joint) <= bounds[1]
    return counts, joint, bounds


def pattern(ice, rough, normal):
    if any(s not in ('L', 'T', 'H') for s in (ice, rough, normal)):
        raise ValueError("unknown direction")
    return (ice, rough, normal) == ('L', 'H', 'H')


def check():
    for n in range(7):
        observed = defaultdict(set)
        for a, b in product(product((False, True), repeat=n), repeat=2):
            counts, joint, _ = table(a, b)
            assert joint == [i for i in range(n) if a[i] and b[i]]
            observed[sum(a), sum(b)].add(counts[0])
        assert len(observed) == (n+1)**2
        for (u, v), found in observed.items():
            low, high = limits(n, u, v)
            assert found == set(range(low, high+1))
    assert [x for x in product("LTH", repeat=3) if pattern(*x)] == [('L', 'H', 'H')]
    assert limits(164, 12, 38) == (0, 12)
    for function, args in [(table, ([True], [])), (table, ([1], [False])),
                           (limits, (4, -1, 2)), (pattern, ('L', '?', 'H'))]:
        try:
            function(*args)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    print("PASS invented overlaps through six indices, ties and four invalid inputs")


if __name__ == "__main__":
    check()
