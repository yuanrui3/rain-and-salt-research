"""Reconstruct the decisions from the archived counts alone."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path


HEADER = ('time material assignment family change K span permuted raw mask strip rank '
          'mode bytes indexed advantage first_K')
FAMILIES = ('Direct', 'Cosine', 'Split')
MODES = ('Raw', 'Mask', 'Strip', 'Rank')


def mean(n, k, width):
    # Sum empty-prefix probabilities using the hockey-stick identity.
    den = comb(n, k)
    missing = comb(n, k+1)-comb(n-width, k+1)
    return n-Fraction(n//width*(2*missing-width*comb(n-width, k)), den)


def check(line):
    fields = line.split()
    assert len(fields) == len(HEADER.split())
    r = dict(zip(HEADER.split(), fields))
    assert r['family'] in FAMILIES
    k, first, span = (int(r[key]) for key in ('K', 'first_K', 'span'))
    n, w, rows = (220, 11, 36) if r['family'] == 'Split' else (208, 13, 33)
    assert 0 <= first <= n and 0 <= k-first <= 412-n
    assert k <= span <= min(first*w, n)+min((k-first)*12, 412-n)
    assert r['change'] == ('nonzero' if k else 'zero')
    expected = mean(n, first, w)+mean(412-n, k-first, 12)
    assert r['permuted'] == f'{float(expected):.6f}'
    rank_bits = (comb(412, k)-1).bit_length()
    sizes = [215, 61+(k+1)//2, 9+rows+(span+1)//2, 9+(16+rank_bits)//8+(k+1)//2]
    assert [int(r[m.lower()]) for m in MODES] == sizes
    winner = min(range(4), key=lambda j: (sizes[j], j))
    assert r['mode'] == MODES[winner]
    assert int(r['bytes']) == sizes[winner] == int(r['indexed'])-4
    win = span < expected and sizes[2] < sizes[1] and sizes[2] < sizes[3]
    assert r['advantage'] == ('yes' if win else 'no')
    return r


def read():
    header, *lines = Path(__file__).with_name('strip.txt').read_text().splitlines()
    assert header == HEADER
    rows = [check(line) for line in lines]
    keys = [(r['time'], r['material'], r['assignment'], r['family']) for r in rows]
    assert keys == list(product('2 3 7 8 10 12 13 14 16'.split(),
                                ('analytic', 'table', 'neural'), ('out', 'in'), FAMILIES))
    return rows


def summary(rows):
    for family, change in product(FAMILIES, ('nonzero', 'zero')):
        group = [r for r in rows if (r['family'], r['change']) == (family, change)]
        sizes = [int(r['bytes']) for r in group]
        counts = Counter(r['mode'] for r in group)
        yield (family, change, len(group), min(sizes), max(sizes), sum(sizes),
               sum(int(r['indexed']) for r in group),
               *(counts[m] for m in MODES), sum(r['advantage'] == 'yes' for r in group))


if __name__ == '__main__':
    print('family change n min max total indexed Raw Mask Strip Rank advantage')
    for row in summary(read()):
        print(*row)
