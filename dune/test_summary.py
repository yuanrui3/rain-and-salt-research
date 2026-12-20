"""Synthetic guardrails for comparing a strip at nested resolutions."""
from fractions import Fraction as F
from itertools import product

from amended import report
from inspect_source import flags
from profiles import parse as coordinates
from strip import cells
from summary import parse, summary


def strip(gap, restore=False):
    # Common two-child coverage at each end, one disputed parent in [2,4).
    rows = []
    for k in range(6):
        x = 3 if k == 5 else 2
        row = [(0,0), (1,0), (x, gap if k == 3 else 0), (62,100), (64,100)]
        if restore and k == 5:
            row.append((2,0))
        rows.append(row)
    return rows


def rejected(text):
    try:
        parse(text)
    except AssertionError:
        return
    raise AssertionError('accepted inconsistent summary')


def patterns():
    # Each line and phase observes the left child, right child or both.
    counts = [0, 0, 0]
    for pattern in product((1, 2, 3), repeat=6):
        rows = []
        for k, mask in enumerate(pattern):
            row = [(0,0), (1,0), (62,100), (64,100)]
            for x in (2, 3):
                if mask & (x-1):
                    row.append((x, 4 if k == 3 else 0))
            rows.append(row)
        parent = cells(rows, 32)[3]
        children = cells(rows, 64)[3]
        assert parent[1] == (F(1,100), (1,2))
        assert sum(x is not None for x in parent) == 3
        supported = sum(all(m & bit for m in pattern) for bit in (1,2))
        counts[supported] += 1
        assert sum(x is not None for x in children) == 4+supported
        assert sum(x == parent[1] for x in children) == supported
        assert max(x[0] for x in children if x) == (F(1,100) if supported else 0)
    assert counts == [602,126,1]


def run():
    assert flags(coordinates(b'0 1\n0.00 0\n1 -9999\n1 -9999\n65535 2\n')) == (2,1,2,1,2,2,2)
    assert flags(coordinates(b'0.001 1\n998.999 -9999.001\n')) == (0,0,1,0,0,1,1)
    patterns()
    groups = {i: strip(0) for i in range(1,30) if i != 26}
    groups[5][2] = groups[5][5] = None
    groups[1] = strip(4)
    groups[2] = strip(4, True)
    groups[3] = strip(8, True)
    groups[4] = strip(2, True)
    groups[6] = strip(9, True)
    groups[7] = [[(0,0),(1,0)]]*6
    groups[8] = [[(k,0),(k+1,1)] for k in range(6)]
    groups[9] = [[(0,0),(9,1)]]*3 + [[(3,0),(4,1)]]*3
    groups[10] = [[(3,0),(4,1)]]*3 + [[(0,0),(9,1)]]*3

    text = report(groups)
    data = parse(text)
    first = data['unflagged']['T01'][2]
    assert first[32].maximum == F(1,100) and first[32].first == 1
    assert first[32].supported == 3 and first[64].supported == 4
    assert first[64].maximum == 0
    other = data['unflagged']['T02'][2]
    assert other[64].supported == 5 and other[64].maximum == other[32].maximum == F(1,100)
    assert other[64].first == 2 and other[64].pair == '1,2'
    table = list(summary(data))
    assert [r.split()[-3:] for r in table if r.startswith('unflagged ')][1:] == [
        ['3','2','1'], ['4','2','1'], ['3','2','1']]
    for j in range(7,11):
        assert all(x is None for x in data['unflagged'][f'T{j:02}'][2].values())
    good = 'score T02 64 5 1 1/100 2 1,2 1 0 0'
    assert good in text
    for bad in ('5 1 1/100 2 1,2 1 1 0', '5 1 1/100 2 1,1 1 0 0',
                '5 1 1/200 2 1,2 0 0 0', '5 0 0 0 none 0 0 0', 'no_relief'):
        rejected(text.replace(good, 'score T02 64 '+bad))
    for bad in ('5,5,0,5,5,5','5,0,0,5,5,0','5,5,0,5,-1,0'):
        assert '5,5,0,5,5,0' in text
        rejected(text.replace('5,5,0,5,5,0', bad))
    print('PASS 729 support patterns, exact thresholds, unavailable cases and 8 corruptions')


if __name__ == '__main__':
    run()
