"""Exact checks on a synthetic trip with binary requirements."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb


def projection(row, n):
    return tuple(row[i]+row[i+bit] for k in range(n)
                 for bit in [1 << k] for i in range(1 << n) if not i & bit)


def rows(n, size):
    cells = 1 << n
    for cuts in combinations(range(1, size+cells), cells-1):
        edges = (0, *cuts, size+cells)
        yield tuple(y-x-1 for x, y in zip(edges, edges[1:]))


def enumerate_tables(n, size):
    groups = {}
    count = 0
    for row in rows(n, size):
        count += 1
        key = projection(row, n)
        a = row[-1]
        lo, hi = groups.get(key, (a, a))
        groups[key] = min(lo, a), max(hi, a)
    assert count == comb(size+(1 << n)-1, (1 << n)-1)
    # Count a tie with home as zero margin.
    margin = max(min(size-2*lo, 2*hi-size) for lo, hi in groups.values())
    assert margin*((1 << n)-1) <= size
    assert max(0, margin) == attainable(n, size)
    return max(0, margin), count


def attainable(n, size):
    k = (1 << n)-1
    r = size // k
    if (size-r) % 2:
        r -= 1
    if r <= 0:
        return 0
    a, b = witness(n)
    low, high = [[x*r for x in row] for row in (a,b)]
    for row in (low, high):
        row[0] += (size-k*r)//2
        row[-1] += (size-k*r)//2
        assert sum(row) == size
    assert projection(low, n) == projection(high, n)
    assert size-2*low[-1] == 2*high[-1]-size == r
    return r


def witness(n):
    m = 1 << (n-1)
    low = [int((n-bin(i).count('1')) % 2 == 1) for i in range(2*m)]
    high = [1-x for x in low]
    low[-1] += m-1
    high[-1] += m-1
    assert sum(low) == sum(high) == 2*m-1
    assert projection(low, n) == projection(high, n)
    assert (low[-1], high[-1]) == (m-1, m)
    return low, high


def check():
    for n in range(2, 6):
        witness(n)
    for n, limit in [(2,9), (3,15)]:
        results = [enumerate_tables(n, s) for s in range(1, limit+1)]
        first = next(s for s, (r, _) in enumerate(results, 1) if r)
        assert first == (1 << n)-1 and results[first-1][0] == 1
    for size in range(1,6):
        assert enumerate_tables(4, size)[0] == 0
    assert attainable(3,14) == 2
    low, high = witness(3)
    low[-1] += 1
    high[-1] += 1
    assert projection(low, 3) == projection(high, 3)
    assert (low[-1], high[-1]) == (4,5)
    for b in (Q(0), Q(1,20), Q(1,7), Q(1,3)):
        t = min(b, Q(1,7))
        low, high = [[x*t for x in row] for row in witness(3)]
        for row in (low, high):
            row[1] += (1-7*t)/2
            row[-1] += (1-7*t)/2
            assert sum(row) == 1 and row[0] <= b
        assert projection(low, 3) == projection(high, 3)
        assert 1-2*low[-1] == 2*high[-1]-1 == t
    for row in witness(3):
        singles = [sum(x for i,x in enumerate(row) if i & b) for b in (1,2,4)]
        pairs = [sum(x for i,x in enumerate(row) if i & b == b) for b in (3,5,6)]
        assert singles == [5]*3 and pairs == [4]*3
        assert Q(5,7)**3 < Q(4,7)**2 / Q(5,7) == Q(16,35) < Q(1,2)


if __name__ == '__main__':
    check()
    print('PASS joint gate tables and sharp margins')
