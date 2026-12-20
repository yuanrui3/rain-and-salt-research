"""Rational controls for the averaging criterion, without storm inputs."""
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from tails import compare


def verify(a, b):
    out = compare(a, b)
    def top(x, k):
        return max(sum(s) for s in combinations(x, k))
    def loss(x, t):
        return sum(max(v-t, 0) for v in x)
    n = len(a)
    assert out.gaps == tuple((top(a, k)-top(b, k))/k for k in range(1, n+1))
    levels = set(a+b) | {Q(0)}
    for x in (a, b):
        for t in levels:
            assert loss(x, t) == max(top(x, k)-k*t for k in range(n+1))
    for direction, w in ((1, out.high_worse), (-1, out.low_worse)):
        exists = any(direction*(loss(a, t)-loss(b, t)) > 0 for t in levels)
        assert exists == (w is not None)
        if w:
            assert w.threshold in levels
            assert w.mean_excess_gap == (loss(a, w.threshold)-loss(b, w.threshold))/n
            assert direction*w.mean_excess_gap > 0
            ds = [direction*g for g in out.gaps]
            assert w.count == ds.index(max(ds))+1
    assert compare(a[::-1], b) == out


if __name__ == "__main__":
    cases = list(combinations_with_replacement(map(Q, ("0", "1/3", "1", "2")), 4))
    for a, b in product(cases, repeat=2):
        verify(a, b)
    assert len(cases)**2 == 1225
    mixed = compare([3, 0], [2, 2])
    assert mixed.high_worse and mixed.low_worse
    assert compare([0, 0], [0, 0]).gaps == (0, 0)
    for a, b in (([], []), ([1], [2, 3]), ([1], [-1])):
        try:
            compare(a, b)
        except ValueError:
            continue
        raise AssertionError("invalid inputs accepted")
    print("All 1,225 rational comparisons, crossings and invalid inputs checked")
