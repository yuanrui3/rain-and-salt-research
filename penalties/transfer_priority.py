"""Extreme scores with one priority order for every fold and policy."""
from functools import lru_cache
from collections import Counter
from transfer_schedule import cases, MINUTES


def tasks(data):
    constant = 0
    items = []
    for fold in range(13):
        a = Counter(t for _, i, t in data if i != fold)
        b = Counter(t for _, i, t in data if i == fold)
        starts = range(1, 178)
        score = {s: sum(a[t] for t in range(s, s+8)) for s in starts}
        best = max(score.values())
        windows = {s: sum(b[t] for t in range(s, s+8)) for s in starts if score[s] == best}
        threshold = sorted((a[t] for t in MINUTES), reverse=True)[7]
        fixed = [t for t in MINUTES if a[t] > threshold]
        constant -= sum(b[t] for t in fixed)
        free = {t: -b[t] for t in MINUTES if a[t] == threshold}
        for k, options in [(1, windows), (8-len(fixed), free)]:
            if k == len(options):
                constant += sum(options.values())
            elif len(set(options.values())) == 1:
                constant += k*next(iter(options.values()))
            else:
                items.append((k, options))
    return constant, items


def extreme(items):
    relevant = sorted(set().union(*(set(row) for _, row in items)))
    bits = {t: 1 << i for i, t in enumerate(relevant)}
    masks = [(k, sum(bits[t] for t in row), row) for k, row in items]

    @lru_cache(None)
    def solve(prefix):
        active = [(m, r) for k, m, r in masks if (m & prefix).bit_count() < k]
        if not active:
            return (0, ()), (0, ())
        low, high = [], []
        for t in relevant:
            if bits[t] & prefix or not any(bits[t] & m for m, _ in active):
                continue
            gain = sum(row.get(t, 0) for _, row in active)
            (a, x), (b, y) = solve(prefix | bits[t])
            low.append((gain+a, (t,)+x))
            high.append((gain+b, (t,)+y))
        return min(low), max(high)

    return solve(0)


if __name__ == '__main__':
    base, items = tasks(cases())
    print('constant', base, 'varying', len(items))
    for name, (score, prefix) in zip(('min', 'max'), extreme(items), strict=True):
        print(name, base+score, *prefix)
