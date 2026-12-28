"""Independently check the bound, hint maps and tiny minimax problems."""
from itertools import product
from math import prod
from pathlib import Path
from visit_hint import bounds, width


def transfers(n, length):
    # Explicit populations by rising width. Include the flat shape once.
    counts = [1] + list(range(n, 0, -1))
    sizes = [0]
    for _ in range(length):
        sizes.append(sum((n+1-i)*c for i, c in enumerate(counts)))
        shifts = sum((2*n+1-i)*c for i, c in enumerate(counts))
        total = sum(counts)
        counts = [1] + [shifts-i*total for i in range(1, n+1)]
    return sizes


def minimum(sizes):
    # Row j gives the least exact product for j+1 nonempty segments.
    best = sizes.copy()
    yield best[-1]
    for j in range(1, len(sizes)-1):
        best = [0]*(j+1) + [
            min(best[m]*sizes[end-m] for m in range(j, end))
            for end in range(j+1, len(sizes))]
        yield best[-1]


def record(sizes, mask):
    run = 1
    factors = []
    for selected in mask:
        if selected:
            factors.append(sizes[run])
            run = 1
        else:
            run += 1
    return (prod(factors)*sizes[run]-1).bit_length()


def worst(sizes, labels):
    return max(record(sizes, [x == y for x in labels]) for y in set(labels))


here = Path(__file__).resolve().parent
archive = {int(a[1]): int(a[2]) for a in map(str.split, (here/'marked-visits.txt').read_text().splitlines())
           if a[0] == 'bits'}
sizes = transfers(255, 65)
floor = [(x-1).bit_length() for x in minimum(sizes)]
assert all(floor[k] == v for k, v in archive.items())
rows = (here/'visit-hint.txt').read_text().splitlines()[1:]
table = [s for s in (here/'VisitHint.md').read_text().splitlines() if s.startswith('| ')][1:]
assert len(rows) == len(table) == 7
for b, row in enumerate(rows):
    m = 64 >> b
    low = worst(sizes, [x & ((1 << b)-1) for x in range(64)])
    high = worst(sizes, [x >> (6-b) for x in range(64)])
    assert low == floor[m] <= high
    expected = (m, floor[m], low, high, 0, b+low)
    assert tuple(map(int, row.split())) == (b, *expected)
    assert bounds(255, 64, b) == expected
    assert table[b] == '| ' + ' | '.join(f'{x:,}' for x in (b, m, floor[m], low, high, b+low)) + ' |'

for n in (1, 2, 4):
    for k in (2, 4):
        sizes = transfers(n, k+1)
        for mask in product((False, True), repeat=k):
            selected = [i+1 for i, on in enumerate(mask) if on]
            assert width(n, k, selected) == record(sizes, mask)
        for b in range(k.bit_length()):
            optimal = min(worst(sizes, labels) for labels in product(range(2**b), repeat=k))
            _, lower, low, high, _, _ = bounds(n, k, b)
            assert lower <= optimal <= min(low, high)
