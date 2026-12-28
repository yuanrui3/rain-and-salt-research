"""Check the witnesses directly and bound them with independent fold optima."""
from pathlib import Path
from itertools import permutations
from test_transfer_schedule import data
from test_transfer_ties import dist, windows
from transfer_priority import extreme

ROOT = Path(__file__).resolve().parent


def choices(rows, fold, prefix):
    order = list(prefix)+[i for i in range(1, 185) if i not in prefix]
    assert sorted(order) == list(range(1, 185))
    training = [t for g, t, _ in rows if g != fold]
    held = [t for g, t, _ in rows if g == fold]
    selected = sorted(order, key=lambda t: -training.count(t))[:8]
    start = max((t for t in order if t <= 177),
                key=lambda s: sum(s <= t < s+8 for t in training))
    return sum(start <= t < start+8 for t in held), sum(t in selected for t in held)


def score(rows, prefix):
    return tuple(map(sum, zip(*(choices(rows, f, prefix) for f in range(13)))))


def bound(rows):
    low, high = 0, 0
    for f in range(13):
        a, b = [0]*184, [0]*184
        for g, t, _ in rows:
            (b if g == f else a)[t-1] += 1
        w, v = windows(a, b, 8), dist(a, b, 8)[8][1]
        low += min(w)-max(v)
        high += max(w)-min(v)
    return low, high


def main():
    rows = data()
    assert score(rows, ()) == (15, 9)
    lines = (ROOT/'transfer-priority.txt').read_text().splitlines()
    assert lines[0] == 'constant 1 varying 4'
    for line, expected, counts in zip(lines[1:], bound(rows), [(15, 20), (18, 9)], strict=True):
        name, value, *order = line.split()
        a, b = score(rows, list(map(int, order)))
        assert (a, b) == counts and a-b == int(value) == expected
        assert name == ('min' if expected < 0 else 'max')
    # Conflicting preferences cannot in general reach the separate extrema.
    for tasks in ([(1, {1: 1, 2: 0}), (1, {1: -1, 2: 0})],
                  [(2, {1: 3, 2: 1, 4: 2}), (1, {1: -1, 3: -2, 4: -4})]):
        scores = []
        for order in permutations(range(1, 5)):
            scores.append(sum(sum([v[t] for t in order if t in v][:k]) for k, v in tasks))
        assert [v for v, _ in extreme(tasks)] == [min(scores), max(scores)]


if __name__ == '__main__':
    main()
