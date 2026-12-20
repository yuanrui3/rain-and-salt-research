"""Synthetic repeat counts, overlapping edge mistakes and input faults."""
from fractions import Fraction as Q
from math import comb

from ledger import TITLE, summarize, unpack, scores
from source import reduce_rows, certificate, from_source, support


def rejects(call, *args):
    try:
        call(*args)
    except (ValueError, AssertionError):
        return
    raise AssertionError('invalid input accepted')


def shapes(spread):
    rows = []
    for g, n in enumerate([2]*93+[3]*24+[4]*8+[5]*2+[1]*379):
        for j in range(n):
            t = 0 if g < 5 else j
            band = spread if g < 5 and j else 100
            rows.append(list(map(str, (len(rows), g, t, band, 100, 100))))
    assert len(rows) == 679
    return rows


def full_size():
    rows = shapes(100)
    text = reduce_rows(rows, [1]*5)
    assert summarize(text).splitlines()[1:] == [
        'total 0 5037208102 0 5037208102 5037208102 1 1',
        'within 0 1 0 1 1 1 1']
    assert reduce_rows(rows[::-1], [1]*5) == text
    rejects(reduce_rows, rows, [Q(11,10)]*5)
    rejects(reduce_rows, rows[1:], [1]*5)
    rejects(summarize, text.replace(TITLE, 'wrong'))
    rejects(summarize, text.replace('88 2 0', '87 2 0'))
    rejects(summarize, text.replace('5 2 1', '5 2 0'))
    rejects(summarize, text+text.splitlines()[1]+'\n')
    rejects(from_source, b'wrong identity')
    # Two mixed parents with two pairs each and one with a single pair.
    # Distinct numeric spellings must not split a temperature label.
    rows = shapes(100)
    visits = {}
    for row in rows:
        g = int(row[1])
        j = visits.get(g, 0)
        visits[g] = j+1
        row[2] = str(j//2 if g in (93,117,125) else j)
        if j % 2:
            row[2] += '.00'
    fixed = scores(unpack(reduce_rows(rows, [1]*5)))[1]
    assert fixed == (0,135,0,135,135)  # 3 * 3 * 15
    assert support(rows[::-1]) == {(2,0):93,(3,0):23,(3,1):1,(4,0):7,
                                   (4,2):1,(5,0):1,(5,2):1}
    rows = shapes(102)
    rows[11][3] = '300'
    table = reduce_rows(rows, [Q(51,50)]*5)
    total, fixed = scores(unpack(table))
    assert fixed == (0,1,0,1,1)
    # One disallowed edge lies in a two-record parent. Counting all
    # matchings that include it leaves four pairs from the rest.
    ways = [1,0,0,0,0]
    for n in [2]*92+[3]*24+[4]*8+[5]*2:
        prior = ways[:]
        for k in range(1,5):
            ways[k] += prior[k-1]*comb(n,2)
            if k >= 2:
                ways[k] += prior[k-2]*3*comb(n,4)
    assert total[2] == ways[4] and total[3] == total[4]-ways[4]
    for r in rows:
        if r[1] == '93':
            r[2] = '0'
    rejects(reduce_rows, rows, [Q(51,50)]*5)


def small():
    # Of the three perfect matchings, one ties, one improves and one fails.
    # A zero-pair parent participates only in the unrestricted comparison.
    blocks = [(4,2,[1,1,2,1,1,Q(11,10)]),(2,0,[1])]
    summary = certificate(blocks, Q(11,10))
    assert scores(unpack(summary)) == ((5,2,2,7,9), (1,1,1,2,3))
    for row in ('1 2 1 0 0 0 0 0 0', '1 3 1 0 0 2 1 3 1',
                '1 4 1 3 1 2 1 6 3', '1 4 2 1 1 2 1 6 3',
                '1 4 1 3 0 4 2 6 3', '1 5 1 3 0 5 5 10 15'):
        rejects(unpack, TITLE+'\n'+row+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    small()
    full_size()
    print('PASS synthetic ties, nested counts, full parent sizes, validation faults')
