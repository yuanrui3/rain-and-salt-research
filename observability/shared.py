"""Small exact assignment checks for the fixed fixtures in Shared.md."""
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from pathlib import Path


def cases():
    text = Path(__file__).with_name("Shared.md").read_text(encoding="utf8")
    table = text.split("|---|---|---|---|---|---|", 1)[1].strip().split("\n\n", 1)[0]
    result = {}
    for row in table.splitlines():
        label, *columns, poses = (s.strip() for s in row.strip("|").split("|"))
        arrays = [tuple(map(int, s.split(","))) for s in columns]
        graphs = tuple(tuple(frozenset(map(int, group)) for group in pose.split())
                       for pose in poses.split(" or "))
        n = len(arrays[0])
        assert 0 < n <= 5 and len(arrays) == 4 and all(len(a) == n for a in arrays)
        assert graphs and all(len(g) == n for g in graphs)
        assert all(row and row <= set(range(n)) for g in graphs for row in g)
        assert label and label not in result
        result[label] = (*arrays, graphs)
    assert len(result) == 11
    return result


def extreme(cost, graph, choose):
    """Return an integer optimum and a witnessing permutation, or None."""
    @lru_cache(None)
    def visit(i, used):
        if i == len(graph):
            return 0, ()
        options = []
        for j in graph[i]:
            bit = 1 << j
            if not used & bit:
                tail = visit(i + 1, used | bit)
                if tail is not None:
                    options.append((cost[i][j] + tail[0], (j,) + tail[1]))
        return choose(options, default=None)
    return visit(0, 0)


def scores(case):
    x, y, a, b, graphs = case
    n = len(x)
    merged = tuple(frozenset.union(*rows) for rows in zip(*graphs))
    # Build each loss separately. Keep the same later point for both forecasts.
    def matrix(prediction):
        return [[abs(xi + pi - yj) for yj in y] for xi, pi in zip(x, prediction)]
    first, second = matrix(a), matrix(b)
    delta = [[p - q for p, q in zip(u, v)] for u, v in zip(first, second)]

    def bounds(graph):
        # Verify the optimizer independently using every bijection in the fixture.
        oracle = {}
        for perm in permutations(range(n)):
            if all(j in graph[i] for i, j in enumerate(perm)):
                d = [y[j] - x[i] for i, j in enumerate(perm)]
                ma = sum(abs(u - v) for u, v in zip(a, d))
                mb = sum(abs(u - v) for u, v in zip(b, d))
                oracle[perm] = (ma, mb, ma - mb)
        intervals = []
        for k, cost in enumerate((first, second, delta)):
            ends = []
            for choose in (min, max):
                match = extreme(cost, graph, choose)
                if not oracle:
                    assert match is None
                    continue
                value, witness = match
                assert value == oracle[witness][k]
                assert value == choose(v[k] for v in oracle.values())
                ends.append(Fraction(value, n))
            intervals.append(tuple(ends))
        return tuple(intervals) if oracle else None

    by_pose = tuple(map(bounds, graphs))
    valid = [s for s in by_pose if s is not None]
    union = bounds(merged)
    relaxed = union[2] if union else None
    failed = tuple(i for i, s in enumerate(by_pose) if s is None)
    if not valid:
        return failed, None, None, relaxed

    def across(k):
        return min(s[k][0] for s in valid), max(s[k][1] for s in valid)
    left, right, paired = map(across, range(3))
    separate = left[0] - right[1], left[1] - right[0]
    for lo, hi in (separate, relaxed):
        assert lo <= paired[0] <= paired[1] <= hi
    return failed, paired, separate, relaxed


def check(case):
    x, y, a, b, graphs = case
    result = scores(case)
    reverse_rows = tuple(g[::-1] for g in graphs)
    reverse_cols = tuple(tuple(frozenset(len(y)-1-j for j in row) for row in g)
                         for g in graphs)
    assert result == scores((x[::-1], y, a[::-1], b[::-1], reverse_rows))
    assert result == scores((x, y[::-1], a, b, reverse_cols))
    assert result == scores((tuple(v+7 for v in x), tuple(v+7 for v in y), a, b, graphs))
    reverse = scores((x, y, b, a, graphs))
    assert reverse[0] == result[0]
    for r, s in zip(result[1:], reverse[1:]):
        assert s == (None if r is None else (-r[1], -r[0]))
    return result


def describe(pair):
    if pair is None:
        return "unavailable"
    lo, hi = pair
    if hi < 0:
        return "A"
    if lo > 0:
        return "B"
    if lo == hi:
        return "tie"
    return "possible tie" if lo == 0 or hi == 0 else "reversal"


def render(pair):
    if pair is None:
        return "unavailable"
    return f"[{pair[0]}, {pair[1]}] {describe(pair)}"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for this audit")
    print("case | infeasible pose indices (zero-based) | paired | separate | union")
    for name, case in cases().items():
        failed, *intervals = check(case)
        print(name, ",".join(map(str, failed)) or "-", *map(render, intervals), sep=" | ")
    print("All optimizer, witness, feasibility, containment and transformation checks passed.")
