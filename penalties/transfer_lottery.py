"""Count omitted scores under independent uniform choices among training maximizers."""
from collections import Counter
from math import comb
from transfer_schedule import cases, MINUTES, BUDGET


def best_subsets(a, b, k):
    cutoff = sorted(a, reverse=True)[k-1]
    count = k-sum(x > cutoff for x in a)
    fixed = sum(y for x, y in zip(a, b, strict=True) if x > cutoff)
    groups = Counter(y for x, y in zip(a, b, strict=True) if x == cutoff)
    terms = Counter({(0, fixed): 1})
    for hits, multiplicity in groups.items():
        nxt = Counter()
        for (used, score), size in terms.items():
            for r in range(min(multiplicity, count-used)+1):
                nxt[used+r, score+r*hits] += size*comb(multiplicity, r)
        terms = nxt
    return Counter({v: n for (j, v), n in terms.items() if j == count})


def combine(left, right):
    result = Counter()
    for x, a in left.items():
        for y, b in right.items():
            result[x+y] += a*b
    return result


def totals(data, k):
    windows = Counter({0: 1})
    free = Counter({0: 1})
    for fold in range(13):
        f = Counter(t for _, g, t in data if g != fold)
        h = Counter(t for _, g, t in data if g == fold)
        a, b = [f[t] for t in MINUTES], [h[t] for t in MINUTES]
        columns = [(sum(a[i:i+k]), sum(b[i:i+k])) for i in range(len(a)+1-k)]
        peak = max(columns)[0]
        windows = combine(windows, Counter(y for x, y in columns if x == peak))
        free = combine(free, best_subsets(a, b, k))
    return windows, free


def main():
    data = cases()
    for k in BUDGET:
        w, f = totals(data, k)
        for name, hist in [('window', w), ('free', f)]:
            print(k, name, *(f'{s}={hist[s]}' for s in sorted(hist)))
        print(k, 'common', *sorted(w.keys() & f.keys()))
        diff = combine(w, {-x: n for x, n in f.items()})
        print(k, 'comparison', sum(n for x, n in diff.items() if x > 0),
              diff[0], sum(n for x, n in diff.items() if x < 0))


if __name__ == '__main__':
    main()
