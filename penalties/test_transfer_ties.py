"""Count maximizing schedules by suffix and omitted hit total."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from transfer_ties import choices
from test_transfer_schedule import data

ROOT = Path(__file__).resolve().parent


def dist(a, b, k):
    table = [(0, Counter({0: 1}))]
    for x, y in reversed(list(zip(a, b, strict=True))):
        new = [table[0]]
        for j in range(1, min(k, len(table))+1):
            v, hist = table[j-1]
            v += x
            added = Counter({s+y: n for s, n in hist.items()})
            if j < len(table):
                score, skipped = table[j]
                if score > v:
                    v, added = score, skipped
                elif score == v:
                    added.update(skipped)
            new.append((v, added))
        table = new
    return table


def stats(hist):
    n = sum(hist.values())
    return n, min(hist), max(hist), Fraction(sum(k*v for k, v in hist.items()), n)


def windows(a, b, k):
    totals = Counter()
    optimum = -1
    x, y = sum(a[:k]), sum(b[:k])
    for start in range(len(a)-k+1):
        if start:
            x += a[start+k-1]-a[start-1]
            y += b[start+k-1]-b[start-1]
        if x > optimum:
            optimum = x
            totals.clear()
        if x == optimum:
            totals[y] += 1
    return totals


def check():
    for a in ([0]*6, [2, 1, 1, 1, 0, 0], [1, 3, 1, 0, 4, 1]):
        b = [2, 0, 1, 2, 0, 3]
        for k in range(1, 7):
            rows = [(sum(a[i] for i in group), sum(b[i] for i in group))
                    for group in combinations(range(len(a)), k)]
            best = max(rows)[0]
            hist = Counter(y for x, y in rows if x == best)
            assert dist(a, b, k)[-1] == (best, hist)
            assert stats(hist) == choices(a, b, k, 'free')[:4]
    original = {(int(r[0]), r[2], int(r[1])): sum(map(int, r[4:6])) for r in
                map(str.split, (ROOT/'transfer-schedule.txt').read_text().splitlines()[1:])
                if r[1] not in ('-1', 'pooled')}
    source = iter((ROOT/'transfer-ties.txt').read_text().splitlines())
    states = []
    for fold in range(13):
        a, b = [0]*184, [0]*184
        for group, t, _ in data():
            (b if group == fold else a)[t-1] += 1
        states.append((a, b, dist(a, b, 33)))
    for k in (1, 4, 8, 16, 33):
        ranges = {}
        for policy in ('repeat', 'window', 'free'):
            totals = [0]*7
            for f, (a, b, dp) in enumerate(states):
                hist = dp[k][1] if policy == 'free' else windows(a, b, k if policy == 'window' else 1)
                n, lo, hi, avg = stats(hist)
                pad = int(policy == 'free' and sum(x > 0 for x in a) < k)
                early = original.pop((k, policy, f))
                assert early in hist
                fields = [k, policy, f, n, lo, hi, avg, pad, early]
                assert next(source) == ' '.join(map(str, fields))
                for j, x in enumerate((n > 1, lo != hi, lo, hi, avg, pad, early)):
                    totals[j] += x
            assert next(source).split() == [str(k), policy, 'sum', *map(str, totals)]
            ranges[policy] = totals[2:4]
        lower, upper = zip(ranges['free'], ranges['window'])
        assert max(lower) <= min(upper)
        assert next(source) == f'{k} comparison overlap'
    assert next(source, None) is None and not original


if __name__ == '__main__':
    check()
