"""Exact overlap counts from the aggregate multiplicities of Epple et al., Table 2."""
from collections import Counter
from datetime import date
from hashlib import sha256
from io import BytesIO
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

SIZES = (1, 2, 2, 2, 2, 2, 2, 3, 3, 3, 5)
YEARS = {2020: 21, 2021: 6}
DIGEST = 'e887313975559bf0c8aed4b20b1a01d8d5e0314d2ca6863ccc5f81c1cec4aecc'


def check_source(raw):
    """Optional input, restricted to the published worksheet used here."""
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('unexpected Table 2 checksum')
    with ZipFile(BytesIO(raw)) as book:
        def xml(name):
            return ElementTree.fromstring(book.read('xl/' + name + '.xml'))
        strings = [''.join(s.itertext()) for s in xml('sharedStrings')]
        assert not xml('worksheets/sheet2').findall('.//{*}c')
        rows = []
        for row in xml('worksheets/sheet1').findall('.//{*}row'):
            cells = row.findall('{*}c')
            assert len(cells) == 2 and all(c.get('t') == 's' for c in cells)
            rows.append([strings[int(c.findtext('{*}v'))] for c in cells])
    assert rows[0] == ['Date (yyyy-mm-dd)', 'Site']
    days = [date.fromisoformat(d) for d, _ in rows[1:]]
    assert len(days) == len(set(days)) and Counter(d.year for d in days) == YEARS
    sites = Counter(s for _, s in rows[1:])
    assert tuple(sorted(sites.values())) == SIZES
    assert all(len({s for d, s in rows[1:] if d.startswith(str(y))}) == n
               for y, n in ((2020, 8), (2021, 3)))
    print('PASS published workbook and aggregate counts', file=sys.stderr)


def divided(sizes):
    """Count whole-group subsets by total size, then take the complement."""
    total = sum(sizes)
    whole = [1] + [0]*total
    for size in sizes:
        for k in range(total, size-1, -1):
            whole[k] += whole[k-size]
    assert sum(whole) == 2**len(sizes)
    return [comb(total, k)-v for k, v in enumerate(whole)]


def partial(sizes):
    """Count actual row choices, tracking whether any group was divided."""
    ways = Counter({(0, False): 1})
    for size in sizes:
        step = Counter()
        for (used, split), count in ways.items():
            for take in range(size+1):
                step[used+take, split or 0 < take < size] += count*comb(size, take)
        ways = step
    for k in range(sum(sizes)+1):
        assert ways[k, True]+ways[k, False] == comb(sum(sizes), k)
    return [ways[k, True] for k in range(sum(sizes)+1)]


def brute(sizes):
    labels = [i for i, n in enumerate(sizes) for _ in range(n)]
    indices = set(range(len(labels)))
    def groups(rows):
        return {labels[j] for j in rows}
    return [sum(bool(groups(s) & groups(indices.difference(s)))
                for s in combinations(sorted(indices), k)) for k in range(len(labels)+1)]


def run():
    for sizes in product((1, 2, 3), repeat=3):
        assert divided(sizes) == partial(sizes) == brute(sizes)
    n = sum(SIZES)
    assert n == sum(YEARS.values())
    assert not any(divided([1]*n))
    assert divided([n])[1:-1] == [comb(n, k) for k in range(1, n)]
    counts = divided(SIZES)
    assert counts == partial(SIZES) == counts[::-1]
    labels = [i for i, nrows in enumerate(SIZES) for _ in range(nrows)]
    direct = sum(any(SIZES[i] != m for i, m in Counter(s).items())
                 for s in combinations(labels, 5))
    assert direct == counts[5]
    assert all(n*counts[k] >= (n-1)*comb(n, k) for k in range(1, n))
    print('year and dated rows', *sorted(YEARS.items()))
    print('multiplicity and groups', *sorted(Counter(SIZES).items()))
    print('selected total_subsets shared_coordinate_subsets disjoint_subsets')
    for k in range(1, n):
        total = comb(n, k)
        print(k, total, counts[k], total-counts[k])


if __name__ == '__main__':
    if len(sys.argv) == 2:
        raw = sys.stdin.buffer.read(130001) if sys.argv[1] == '-' else Path(sys.argv[1]).read_bytes()
        check_source(raw)
    elif len(sys.argv) != 1:
        raise SystemExit('supply at most one Table 2 workbook')
    run()
