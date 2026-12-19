"""Exact arithmetic on published means. This file never reads storm inputs."""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path

UNIT = F(1, 10**9)
METHODS = ('last 4096', 'history 4096', 'history 128')
LABELS = ('thickness', 'order', 'net rough', 'net angle', 'table rough', 'table angle')
MARGINS = tuple(map(F, ['.001', '.001', '.00005', '.005', '.00005', '.005']))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def printed(text):
    check(len(text.split('.')[-1]) == 9, 'nine decimal places required')
    return F(text)


def fmt(value):
    return f'{float(value):.12f}'


def read_table(lines):
    values = {}
    for wind in ('Wind', 'Calm'):
        block = lines[lines.index(wind)+1:]
        for ref in ('Continuous', 'Two seconds'):
            start = block.index(ref) + 2
            for row in block[start:start+6]:
                fields = row.split()
                label = ' '.join(fields[:-6])
                if label in METHODS:
                    key = wind, ref, label
                    check(key not in values, 'duplicate method')
                    values[key] = tuple(map(printed, fields[-6:]))
    check(len(values) == 12, 'missing summary rows')
    return values


def margin_audit(lines, table):
    start = lines.index('128 minus 4096, continuous labels, full windy history') + 2
    small = table['Wind', 'Continuous', 'history 128']
    dense = table['Wind', 'Continuous', 'history 4096']
    print('cost metric, difference, upper, margin, slack in native units')
    for i, label in enumerate(LABELS):
        parts = lines[start+i].split()
        check(' '.join(parts[:-5]) == label, 'metric label')
        d, lo, hi, margin = map(printed, parts[-5:-1])
        check(lo <= hi and margin == MARGINS[i], 'interval or margin')
        check(abs(small[i] - dense[i] - d) <= 3*UNIT/2, 'mean rounding')
        check(hi + UNIT/2 < margin and parts[-1] == 'True', 'strict margin')
        print(label, *map(fmt, (d, hi, margin, margin-hi)))
    print('PASS six marginal upper limits below fixed margins after rounding')


def terms(a, b):
    return (abs(a)+abs(b))/F(2), abs(a-b), min(abs(a), abs(b)) if a*b > 0 else F(0)


def verify_identity():
    grid = range(-32, 33)
    for a, b in product(grid, repeat=2):
        e, d, c = terms(a, b)
        check(e == c + d/F(2) and (e, d, c) == terms(b, a), 'absolute error identity')
    print('PASS identity and exchange', len(grid)**2)


def decompose(table):
    print('condition, C_last C_history gain_E gain_C gain_D/2 share_C low high')
    for wind, ref in product(('Wind', 'Calm'), ('Continuous', 'Two seconds')):
        e0, d0 = table[wind, ref, METHODS[0]][:2]
        e1, d1 = table[wind, ref, METHODS[1]][:2]
        c0, c1 = e0-d0/2, e1-d1/2
        check(min(c0, c1) >= 0, 'negative shared magnitude')
        de, dc, half = e0-e1, c0-c1, (d0-d1)/2
        check(de == dc + half, 'decomposition')
        share = ['undefined']*3
        if de:
            check(abs(de) > UNIT, 'unstable denominator')
            # All corners for the two printed differences. The denominator
            # stays on one side of zero, so these enclose the entire rectangle.
            bounds = [1-(half+y)/(de+x) for x, y in product(
                (-UNIT, UNIT), (-UNIT/2, UNIT/2))]
            share = list(map(fmt, (dc/de, min(bounds), max(bounds))))
        print(wind, ref, *map(fmt, (c0, c1, de, dc, half)), *share)


def count_weights(n):
    # At each draw the resampled storm is in one of two equal halves.
    weights = [comb(n, k) for k in range(n+1)]
    recurrence = [1]
    for _ in range(n):
        recurrence = [a+b for a, b in zip([0]+recurrence, recurrence+[0])]
    check(weights == recurrence and sum(weights) == 2**n, 'convolution')
    if n <= 8:
        brute = [0]*(n+1)
        for bits in product((0, 1), repeat=n):
            brute[sum(bits)] += 1
        check(weights == brute, 'small enumeration')
    return weights


def paired_interval(values):
    n = len(values)
    a, b = sorted(set(values))
    check(values.count(a) == values.count(b), 'unequal halves')
    weights = count_weights(n)
    def quantile(p):
        cumulative = 0
        for k, weight in enumerate(weights):
            cumulative += weight
            if cumulative >= p * sum(weights):
                return ((n-k)*a + k*b)/n
        raise AssertionError('empty distribution')
    return quantile(F(1, 40)), quantile(F(39, 40))


def synthetic_pairing(table):
    def make(method):
        e, d = table['Wind', 'Continuous', method][:2]
        records = []
        for level in [F(0)]*48 + [2*d]*48:
            a, b = e+level/2, e-level/2
            actual_e, actual_d, _ = terms(a, b)
            check((actual_e, actual_d) == (e, level), 'unrealizable score')
            records.append((a, b))
        check(sum(terms(*r)[1] for r in records)/96 == d, 'effect mean')
        return records

    last, history = map(make, METHODS[:2])
    for n in range(1, 9):
        count_weights(n)
    print('PASS binomial coefficients, convolution and enumeration up to eight draws')
    print('invented pairing, history minus last effect MAE, exact percentiles, includes zero')
    endpoints, means = [], []
    for pairing, other in [('aligned', history), ('opposed', history[::-1])]:
        check(sorted(other) == sorted(history), 'marginals')
        endpoint, effect = [], []
        for row, alternate in zip(last, other):
            e0, d0, _ = terms(*row)
            e1, d1, _ = terms(*alternate)
            endpoint.append(e1-e0)
            effect.append(d1-d0)
        endpoints.append(endpoint)
        means.append(sum(effect)/len(effect))
        lo, hi = paired_interval(effect)
        print(pairing, *map(fmt, (means[-1], lo, hi)), lo <= 0 <= hi)
    check(endpoints[0] == endpoints[1] and means[0] == means[1], 'pairing mismatch')


if __name__ == '__main__':
    lines = Path(__file__).with_name('results.txt').read_text(encoding='utf8').splitlines()
    table = read_table(lines)
    margin_audit(lines, table)
    verify_identity()
    decompose(table)
    synthetic_pairing(table)
