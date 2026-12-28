"""Exact sensitivity over every training-optimal schedule."""
from collections import Counter
from fractions import Fraction
from math import comb
from transfer_schedule import cases, schedules, MINUTES, BUDGET


def choices(train, test, k, policy):
    if policy == 'free':
        cutoff = sorted(train, reverse=True)[k-1]
        fixed = sum(v for u, v in zip(train, test, strict=True) if u > cutoff)
        tied = sorted(v for u, v in zip(train, test, strict=True) if u == cutoff)
        take = k-sum(x > cutoff for x in train)
        low, high = fixed+sum(tied[:take]), fixed+sum(tied[-take:])
        mean = fixed+Fraction(take*sum(tied), len(tied))
        return comb(len(tied), take), low, high, mean, int(cutoff == 0)
    assert policy in ('repeat', 'window')
    length = 1 if policy == 'repeat' else k
    rows = [(sum(train[i:i+length]), sum(test[i:i+length])) for i in range(len(train)-length+1)]
    best = max(rows)[0]
    values = [y for x, y in rows if x == best]
    return len(values), min(values), max(values), Fraction(sum(values), len(values)), 0


def run():
    data = cases()
    for k in BUDGET:
        limits = {}
        for policy in ('repeat', 'window', 'free'):
            rows = []
            for pair in range(13):
                fit = [r for r in data if r[1] != pair]
                a = Counter(t for _, _, t in fit)
                b = Counter(t for _, i, t in data if i == pair)
                row = choices([a[t] for t in MINUTES], [b[t] for t in MINUTES], k, policy)
                n, low, high, mean, pad = row
                early = sum(b[t] for t in set(schedules(fit, k)[policy]))
                assert low <= early <= high and low <= mean <= high
                print(k, policy, pair, *row, early)
                rows.append((n > 1, low != high, low, high, mean, pad, early))
            totals = [sum(vals) for vals in zip(*rows, strict=True)]
            print(k, policy, 'sum', *totals)
            limits[policy] = totals[2:4]
        a, b = limits['window']
        c, d = limits['free']
        print(k, 'comparison', 'window' if a > d else 'free' if c > b else 'overlap')


if __name__ == '__main__':
    run()
