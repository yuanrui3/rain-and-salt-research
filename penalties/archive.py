"""Bound tail gaps from archived pooled and fixed-fit omission RMS alone."""
from csv import DictReader
from fractions import Fraction
from itertools import accumulate, groupby
from math import isqrt
from pathlib import Path

UNIT = 10**30
PAD = UNIT // 10**12
EPS = UNIT // 10**9
N = 164
CHANNELS = ('ice', 'byte_rough', 'byte_normal', 'continuous_rough', 'continuous_normal')


def limits(text):
    ticks = Fraction(text) * UNIT
    if ticks.denominator != 1 or ticks < 0:
        raise ValueError('invalid or unsupported RMS precision')
    return max(0, int(ticks)-PAD), int(ticks)+PAD


def recover(n, total, omitted):
    a, b = total
    c, d = omitted
    if not (n >= 2 and 0 <= a <= b and 0 <= c <= d):
        raise ValueError('invalid RMS range or sample size')
    lo = max(0, n*a*a - (n-1)*d*d)
    hi = n*b*b - (n-1)*c*c
    if hi < lo:
        raise ValueError('impossible omission')
    root = isqrt(hi)
    return isqrt(lo), root + (root*root < hi)


def gaps(high, low):
    def sums(values, end):
        return accumulate(sorted((v[end] for v in values), reverse=True))
    for a, b, c, d in zip(sums(high, 0), sums(high, 1),
                          sums(low, 0), sums(low, 1), strict=True):
        yield a-d, b-c  # Bounds on sums, still in ticks.


def label(k, bounds):
    lo, hi = bounds
    if lo > k*EPS:
        return 'positive'
    if hi < -k*EPS:
        return 'negative'
    return 'zero' if lo == hi == 0 else 'unresolved'


def read():
    with (Path(__file__).resolve().parents[1]/'deletion/scores.txt').open() as f:
        rows = list(DictReader(f, delimiter=' '))
    data = {(r['channel'], int(r['index'])): r for r in rows}
    if len(rows) != len(data) or set(data) != {(s, i) for s in CHANNELS for i in range(N)}:
        raise ValueError('missing or duplicate observations')
    for name in CHANNELS:
        arms = []
        for arm in ('both', 'main'):
            totals = {limits(data[name, i]['all_'+arm]) for i in range(N)}
            if len(totals) != 1:
                raise ValueError('inconsistent pooled RMS')
            fixed = [limits(data[name, i]['fixed_'+arm]) for i in range(N)]
            arms.append((totals.pop(), fixed))
        yield name, arms


def ranges(arms):
    high, low = [[recover(N, total, item) for item in fixed] for total, fixed in arms]
    return list(gaps(high, low))


if __name__ == '__main__':
    for name, arms in read():
        items = enumerate(ranges(arms), 1)
        for result, group in groupby(items, key=lambda pair: label(*pair)):
            ks = [k for k, _ in group]
            print(name, ks[0], ks[-1], result)
