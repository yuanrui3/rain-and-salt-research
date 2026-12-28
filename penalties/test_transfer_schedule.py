"""Verify weather-pair omissions, all schedules and their scores."""
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent


def data():
    rows = [r for r in map(str.split, (ROOT/'transfer-support.txt').read_text().splitlines()) if r[0] != 'peak']
    assert len(rows) == 34
    assert len({tuple(r[:4]) for r in rows}) == 34
    assert all(r[5:7] == ['33', '1'] for r in rows)
    return [(int(r[1])//2, int(r[4]), int(r[0] == 'neural')) for r in rows]


def optimal(train):
    # For each suffix and budget retain best hit count, then earliest index set.
    best = [(0, ())]
    freq = Counter(t for _, t, _ in train)
    for minute in range(184, 0, -1):
        updated = [(0, ())]
        for k in range(1, min(33, len(best))+1):
            value, tail = best[k-1]
            choice = (value+freq[minute], (minute,)+tail)
            if k < len(best) and best[k][0] > choice[0]:
                choice = best[k]
            updated.append(choice)
        best = updated
    return best


def check():
    rows = data()
    src = iter((ROOT/'transfer-schedule.txt').read_text().splitlines())
    support = {t for _, t, _ in rows}
    shortest = min(b-a+1 for a in range(1, 185) for b in range(a, 185)
                   if all(a <= x <= b for x in support))
    assert next(src) == f'minimum window free {shortest} {len(support)}'
    best = {f: optimal([r for r in rows if r[0] != f]) for f in range(-1, 13)}
    for budget in (1, 4, 8, 16, 33):
        counts = Counter()
        for fold in range(-1, 13):
            fit = [t for g, t, m in rows if g != fold]
            score = [(t, m) for g, t, m in rows if fold < 0 or g == fold]
            index = min(range(1, 186-budget), key=lambda a: -sum(a <= t < a+budget for t in fit))
            for name, times in [('repeat', best[fold][1][1]*budget),
                                ('window', tuple(range(index, index+budget))),
                                ('free', best[fold][budget][1])]:
                row = next(src).split()
                assert row[:4] == [str(budget), str(fold), name, str(len(score))]
                assert tuple(map(int, row[6].split(','))) == times
                for mode in (0, 1):
                    count = sum(m == mode and t in times for t, m in score)
                    assert count == int(row[4+mode])
                    if fold >= 0:
                        counts[name, mode] += count
        for name in ('repeat', 'window', 'free'):
            assert next(src) == f'{budget} pooled {name} 34 {counts[name, 0]} {counts[name, 1]}'
    assert next(src, None) is None


if __name__ == '__main__':
    check()
