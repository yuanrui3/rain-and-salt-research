"""Exhaust the deletion subsets on small invented scans with fixed geometry."""
from fractions import Fraction as F
from itertools import combinations, product

import amended
from check_support import verify
from strip import cells
from support import audit, certificate, report


def exhaustive(lines, n, cutoff, expected, new_conflict=False):
    # These fixtures have a common [0,2] window and initial relief 100.
    grid = cells(lines, n)
    assert grid[:2] == ((0, 2), 100)
    answer = certificate(lines, grid, cutoff)
    audit(lines, grid, cutoff, answer)
    assert answer == expected
    supported, conflicts, witness = answer
    keys = [(k, i) for k, line in enumerate(lines) for i in range(len(line))]
    masks = []
    for j in range(n):
        left, right = F(2*j,n), F(2*j+2,n)
        masks.append([[(k,i) for i,(x,_) in enumerate(row)
                       if left <= x < right or (x == 2 and j == n-1)]
                      for k,row in enumerate(lines)])
    budget = 400*cutoff
    best = len(keys)+1
    checked = 0
    created = False
    for size in range(len(keys)+1):
        for erased in combinations(keys, size):
            checked += 1
            removed = set(erased)
            active, bad = set(), set()
            for j, rows in enumerate(masks):
                remain = [[lines[k][i][1] for k,i in row if (k,i) not in removed]
                          for row in rows]
                if not all(remain):
                    continue
                active.add(j)
                changes = [[v-u for u,v in product(remain[i], remain[i+3])]
                           for i in range(3)]
                if any(min(x)-max(y) > budget for x,y in product(changes, repeat=2)):
                    bad.add(j)
            assert conflicts & active <= bad
            if size == 1 and bad-conflicts:
                created = True
            if not bad:
                best = min(best, size)
            if not removed:
                assert (active, bad) == (supported, conflicts)
            if removed == witness:
                assert active == supported-conflicts and not bad
    assert best == len(witness)
    assert checked == 2**len(keys)
    assert created == new_conflict
    return checked


def pair(left, right):
    return [[(0, left if k == 3 else 0), (2, 100+right if k == 3 else 100)]
            for k in range(6)]


def must_reject(fn, error):
    try:
        fn()
    except error:
        return
    raise AssertionError('invalid certificate or baseline accepted')


def main():
    cut = F(1,100)
    total = exhaustive(pair(4,0), 2, cut, ({0,1},set(),set()))
    total += exhaustive(pair(5,-5), 2, cut, ({0,1},{0,1},{(0,0),(0,1)}))
    total += exhaustive(pair(5,0), 4, cut, ({0,3},{0},{(0,0)}))
    # The only return in the second bin of row 0 lies on the shared edge.
    edge = pair(0,5)
    edge[0] = [(0,0), (1,100), (3,100)]
    total += exhaustive(edge, 2, cut, ({0,1},{1},{(0,1)}))
    unequal = pair(5,0)
    unequal[0].append((F(1,2),0))
    total += exhaustive(unequal, 2, cut, ({0,1},{0},{(1,0)}))
    # All six groups have two records. The first group wins the tie.
    dense = [[(0,y),(2,y)] for y in (0,100,100,20,100,100)]
    total += exhaustive(dense, 1, cut, ({0},{0},{(0,0),(0,1)}))
    # A deletion can expose a new conflict without destroying support.
    wide = dense.copy()
    wide[3] = [(0,0),(2,20)]
    total += exhaustive(wide, 1, cut, ({0}, set(), set()), new_conflict=True)
    for wrong in ({(0,0)}, {(1,0),(1,1)}, {(0,0),(0,1),(1,1)}):
        must_reject(lambda: audit(dense, cells(dense,1), cut, ({0},{0},wrong)), AssertionError)

    groups = {j: pair(0,0) for j in range(1,30) if j != 26}
    groups[5][2] = groups[5][5] = None
    groups[1] = pair(5,-5)
    groups[14] = pair(0,4)
    ref = amended.report(groups)+'\n'
    rows = report(groups, ref).splitlines()
    assert len(rows) == 246 and 'T05 missing_line3' in rows and 'T26 missing' in rows
    assert 'T01 unflagged 64 1/100 2 2 2 0 unavailable' in rows
    assert 'T14 partial 64 1/200 2 1 1 1 reduced' in rows
    assert 'T14 partial 64 1/100 2 0 0 2 unchanged' in rows
    must_reject(lambda: report(groups, ref.replace('T26 missing','T26 absent')), ValueError)
    text = '\n'.join(rows)
    counts = verify(ref, text).splitlines()
    assert 'unflagged 64 1/100 21 20 0 1 1' in counts
    assert 'partial 64 1/200 6 5 1 0 0' in counts
    good = 'T01 unflagged 64 1/100 2 2 2 0 unavailable'
    for bad in ('2 2 1 0 unavailable', '2 2 3 0 unavailable', '2 2 2 0 reduced',
                '2 0 0 2 unchanged', '2 1 1 0 reduced'):
        altered = text.replace(good, 'T01 unflagged 64 1/100 '+bad)
        must_reject(lambda: verify(ref, altered), AssertionError)
    print('PASS', total, 'deletion subsets, boundary, ties, lost support and original report check')


if __name__ == '__main__':
    main()
