"""Independent interval membership and ordered-pair check for exact line records."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from itertools import product


def verify(lines, bins, outcome):
    """Reconstruct using sorted positions and direct comparisons to bin edges."""
    assert bins > 0 and len(lines) == 6 and all(lines)
    ordered = [sorted((F(x), F(y)) for x, y in line) for line in lines]
    a = max(row[0][0] for row in ordered)
    b = min(row[-1][0] for row in ordered)
    if b <= a:
        assert outcome == ((a,b), None, None, None)
        return
    initial = [y for row in ordered[:3] for x, y in row if a <= x <= b]
    r = max(initial)-min(initial) if initial else None
    counts = tuple(sum(a <= x <= b for x, _ in row) for row in ordered)
    assert outcome[:3] == ((a,b), r, counts)
    if not r:
        assert outcome[3] is None
        return
    edges = [((bins-i)*a + i*b)/bins for i in range(bins+1)]
    columns = [[] for _ in range(bins)]
    for row, count in zip(ordered, counts, strict=True):
        xs, ys = zip(*row)
        stops = [bisect_left(xs, t) for t in edges[:-1]]+[bisect_right(xs, b)]
        assert stops[-1]-stops[0] == count
        for j in range(bins):
            columns[j].append(ys[stops[j]:stops[j+1]])
    for group, recorded in zip(columns, outcome[3], strict=True):
        if not all(group):
            assert recorded is None
            continue
        gap = {(i+1, j+1): min(group[i+3]) + min(group[j])
               - max(group[i]) - max(group[j+3]) for i, j in product(range(3), repeat=2)}
        greatest = max(gap.values())
        pair = min(key for key in gap if gap[key] == greatest) if greatest > 0 else None
        e = max(F(0), greatest/4)
        assert recorded == (e/r, pair)
        # One change that the three lines can implement at exactly this tolerance.
        change = min(max(group[i+3])-min(group[i]) for i in range(3))+2*e
        for i in range(3):
            low = max(min(group[i])-e, min(group[i+3])-e-change)
            high = min(max(group[i])+e, max(group[i+3])+e-change)
            assert low <= high
        if e:
            # For any smaller tolerance, the gap witness exceeds four times it.
            assert gap[pair] == 4*e and gap[pair] > 4*(e-e/10**6)
