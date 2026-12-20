"""Reconstruct the two counts from local summaries without any individual data."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb, prod
from pathlib import Path


TITLE = 'groups size pairs below1 below2 through1 through2 fit1 fit2'


def all_counts(n):
    return 1, comb(n, 2), 3*comb(n, 4)


@cache
def graphs(n):
    """Group all simple graphs by edge and disjoint-edge-pair counts."""
    edges = list(combinations(range(n), 2))
    records = {}
    for mask in range(1 << len(edges)):
        active = [e for j,e in enumerate(edges) if mask & (1 << j)]
        two = sum(not set(a).intersection(b) for a,b in combinations(active, 2))
        records.setdefault((1,len(active),two), []).append(mask)
    return records


def nested(n, levels):
    choices = graphs(n)
    low, middle, high = (choices.get(key, ()) for key in levels[:3])
    return any(any((x & y) == x for x in low) and any((z & y) == y for z in high)
               for y in middle)


def unpack(text):
    header, *rows = text.splitlines()
    if header != TITLE:
        raise ValueError('heading')
    result = []
    keys = []
    for line in rows:
        copies, n, k, a, b, c, d, e, f = map(int, line.split())
        if not 1 <= copies <= 127 or not 2 <= n <= 5 or not 0 <= 2*k <= n:
            raise ValueError('group')
        levels = ((1,a,b), (1,c,d), (1,e,f), all_counts(n))
        if not (0 <= a <= c <= e <= levels[-1][1] and 0 <= b <= d <= f <= levels[-1][2]):
            raise ValueError('nested counts')
        if not nested(n, levels):
            raise ValueError('no nested graphs with these counts')
        if not levels[1][k]:
            raise ValueError('observed partition excluded')
        keys.append((n,k,a,b,c,d,e,f))
        result.extend([(n,k,levels)]*copies)
        if len(result) > 127:
            raise ValueError('too many parents')
    if keys != sorted(set(keys)):
        raise ValueError('duplicate or unordered totals')
    return result


def totals(groups, level):
    # With m possible edges, even the number of unrestricted subsets
    # is at most 2**m. Thus a base larger than 2**m separates coefficients.
    base = 1 << (1+sum(comb(n, 2) for n, k, levels in groups))
    degree = sum(k for n, k, levels in groups)
    encoded = prod(1+levels[level][1]*base+levels[level][2]*base**2
                   for n,k,levels in groups)
    return encoded // base**degree % base, prod(levels[level][k] for n,k,levels in groups)


def scores(groups):
    rows = tuple(zip(*(totals(groups, i) for i in range(4)), strict=True))
    if not all(0 <= a < b <= c <= d for a,b,c,d in rows):
        raise ValueError('missing tie or inconsistent counts')
    return tuple((a, b-a, d-b, c, d) for a,b,c,d in rows)


def summarize(text):
    groups = unpack(text)
    if Counter(n for n,k,p in groups) != {2:93, 3:24, 4:8, 5:2} or sum(k for n,k,p in groups) != 5:
        raise ValueError('parent sizes or observed count')
    result = scores(groups)
    if result[0][-1] != 5037208102:
        raise ValueError('total')
    lines = ['control lower equal higher fit_5_percent total inclusive_share fit_share']
    for name, (a,b,c,t,n) in zip(('total','within'),result,strict=True):
        lines.append(f'{name} {a} {b} {c} {t} {n} {Fraction(a+b,n)} {Fraction(t,n)}')
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    print(summarize(Path(__file__).with_name('groups.txt').read_text(encoding='ascii')), end='')
