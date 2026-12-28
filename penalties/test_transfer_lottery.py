"""Compare independent score polynomials at more points than their degree."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import prod
from pathlib import Path
from test_transfer_schedule import data
from test_transfer_ties import dist, windows
from transfer_lottery import best_subsets, combine

ROOT = Path(__file__).resolve().parent


def value(hist, x):
    return sum(n*x**k for k, n in hist.items())


def test():
    for a in ([0]*5, [1, 3, 1, 0, 0], [2, 2, 1, 1, 1]):
        b = [1, 0, 3, 2, 0]
        for k in range(1, 6):
            scores = [(sum(a[i] for i in z), sum(b[i] for i in z)) for z in combinations(range(5), k)]
            opt = max(scores)[0]
            assert best_subsets(a, b, k) == Counter(y for x, y in scores if x == opt)
    assert combine({1: 2, 3: 1}, {0: 2, 2: 1}) == {1: 4, 3: 4, 5: 1}
    cases = data()
    pieces = []
    for pair in range(13):
        a, b = [0]*184, [0]*184
        for i, t, _ in cases:
            (b if i == pair else a)[t-1] += 1
        pieces.append((a, b, dist(a, b, 33)))
    summaries = {(int(row[0]), row[1]): row for row in
                 map(str.split, (ROOT/'transfer-ties.txt').read_text().splitlines()) if row[2] == 'sum'}
    lines = iter((ROOT/'transfer-lottery.txt').read_text().splitlines())
    for k in (1, 4, 8, 16, 33):
        distributions = []
        for name in ('window', 'free'):
            budget, policy, *values = next(lines).split()
            assert (budget, policy) == (str(k), name)
            hist = dict(tuple(map(int, item.split('='))) for item in values)
            assert len(hist) == len(values) and min(hist) >= 0 and max(hist) <= len(cases)
            assert min(hist.values()) > 0
            factors = [windows(a, b, k) if name == 'window' else dp[k][1] for a, b, dp in pieces]
            assert sum(map(max, factors)) <= len(cases)
            for x in range(len(cases)+1):
                assert value(hist, x) == prod(value(factor, x) for factor in factors)
            r = summaries[k, name]
            assert (min(hist), max(hist)) == tuple(map(int, r[5:7]))
            assert Fraction(sum(i*j for i, j in hist.items()), sum(hist.values())) == Fraction(r[7])
            distributions.append(hist)
        w, f = distributions
        assert next(lines).split() == [str(k), 'common', *map(str, sorted(set(w) & set(f)))]
        wins = sum(n*sum(f.get(y, 0) for y in range(x)) for x, n in w.items())
        ties = sum(n*f.get(x, 0) for x, n in w.items())
        losses = sum(w.values())*sum(f.values())-wins-ties
        assert next(lines).split() == [str(k), 'comparison', str(wins), str(ties), str(losses)]
        if k > 1:
            assert min(wins, ties, losses) > 0
    assert next(lines, None) is None


if __name__ == '__main__':
    test()
