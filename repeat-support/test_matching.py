"""Brute force small graphs, disjoint pairs, known denominators and ties."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import factorial
from pathlib import Path
import sys

from matching import spread, endpoints, polynomial, compare

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'soil-colour'))
from shape import Group, witness


def disjoint(edges):
    return len(set(v for edge in edges for v in edge)) == 2*len(edges)


def local():
    num = 0
    for n in range(2, 6):
        edges = [(i,j) for i in range(n) for j in range(i+1, n)]
        assert tuple(edges) == endpoints(n)
        for active in product((False, True), repeat=len(edges)):
            good = [e for e, flag in zip(edges, active) if flag]
            brute = tuple(sum(disjoint(p) for p in combinations(good, k)) for k in range(3))
            assert polynomial(n, good) == brute
            num += 1
    return num


def global_check(blocks, bound):
    # Enumerate complete k-edge subsets across all parents at once.
    edges = []
    for i, (n, k, costs) in enumerate(blocks):
        for (a,b), value in zip(combinations(range(n), 2), costs, strict=True):
            edges.append((i, ((i,a), (i,b)), value))
    sizes = [block[1] for block in blocks]
    expected = [[0]*3 for _ in range(2)]
    for subset in combinations(edges, sum(sizes)):
        if not disjoint([e[1] for e in subset]):
            continue
        top = max(e[2] for e in subset)
        col = 0 if top < bound else 2 if top > bound else 1
        expected[0][col] += 1
        if all(sum(e[0] == i for e in subset) == k for i, k in enumerate(sizes)):
            expected[1][col] += 1
    assert compare(blocks, bound) == tuple(map(tuple, expected))
    return sum(expected[0])


def denominator():
    # Use only parent sizes. Count matchings by choosing their vertices
    # and pairing them, independently of degrees or measured costs.
    sizes = [2]*93 + [3]*24 + [4]*8 + [5]*2
    blocks = [(n, int(j<5), [1]*(n*(n-1)//2)) for j,n in enumerate(sizes)]
    ways = [1]+[0]*5
    for n in sizes:
        nxt = [0]*6
        for i, v in enumerate(ways):
            for k in range(min(5-i, n//2)+1):
                w = factorial(n)//(factorial(n-2*k)*factorial(k)*2**k)
                nxt[i+k] += v*w
        ways = nxt
    assert ways[5] == 5037208102
    assert compare(blocks, 1) == ((0, ways[5], 0), (0, 1, 0))


def check_spread():
    assert spread((3,5,2), (6,10,4)) == 1
    assert spread((1,2,4), (1,1,1)) == 4
    for x in product((1,2,4), repeat=3):
        for y in product((1,2,4), repeat=3):
            cost = spread(x, y)
            assert cost == max(Group((x,y)).products[:3])
            assert cost == spread(y, tuple(7*v for v in x))
            for d in (Q(0), Q(1,3), Q(3,5)):
                assert (cost <= ((1+d)/(1-d))**2) == (witness((x, y), d) is not None)


def rejects(action, *args):
    try:
        action(*args)
    except ValueError:
        return
    raise AssertionError('missing rejection')


def main():
    graphs = local()
    blocks = [(5,2,[1,4,2,1,1,3,2,1,5,1]),(3,1,[2,1,3]),(2,0,[1]),(4,0,[4]*6)]
    totals = [global_check(blocks, b) for b in range(7)]
    assert len(set(totals)) == 1
    denominator()
    check_spread()
    rejects(polynomial, 6, [])
    rejects(polynomial, 3, [(0,1), (0,1)])
    rejects(polynomial, 2, [(1,1)])
    rejects(compare, [(2,0,[1])], 1)
    rejects(compare, [(3,2,[1,1,1])], 1)
    rejects(compare, [(4,2,[1])], 1)
    rejects(spread, (1,2,3), (4,0,6))
    print('PASS', graphs, 'graphs,', totals[0], 'matchings at seven thresholds, 729 band pairs')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
