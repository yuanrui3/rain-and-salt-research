"""Compare a continuous bound with direct enumeration of integer populations."""
from fractions import Fraction as Q
from itertools import product, combinations_with_replacement
from collections import Counter


def limit(D, e):
    return min(D, (D+3*e)/4, (1+6*e)/7)


def example(D, e):
    t = limit(D, e)
    u = max(0, t-e)
    rows = [(t,1,1,0,1), (u,1,0,1,0), (u,0,1,1,0), (u,0,0,0,1),
            ((1-t)/2,1,1,1,1), ((1-t)/2-3*u,0,0,0,0)]
    assert min(row[0] for row in rows) >= 0
    return tuple(row for row in rows if row[0])


def measure(rows):
    assert sum(r[0] for r in rows) == 1
    costs = []
    for k in (1,2):
        h = Counter()
        for r in rows:
            h[r[k], r[3]] += r[0]
            h[r[k], r[4]] -= r[0]
        costs.append(sum(map(abs,h.values()))*Q(1,2))
    D = sum(w for w,l,c,a,b in rows if a != b)
    p, q = [sum(r[0] for r in rows if r[1]*r[2]*r[i]) for i in (3,4)]
    return D, max(costs), p, q


def integer_test(n):
    # The remaining population can be split arbitrarily between shared
    # success and shared failure. Neither affects the two TV distances.
    best = [[0]*(n+1) for _ in range(n+1)]
    events = list(product((0,1), repeat=3))
    for changes in range(n+1):
        for ids in combinations_with_replacement(range(8),changes):
            delta = [[0,0],[0,0]]
            left = right = 0
            for i in ids:
                l,c,a = events[i]
                delta[0][l] += 1-2*a
                delta[1][c] += 1-2*a
                left += l*c*a
                right += l*c*(1-a)
            error = max(sum(map(abs,d)) for d in delta)
            for common in range(n-changes+1):
                score = min(n-2*(left+common), 2*(right+common)-n)
                best[changes][error] = max(best[changes][error],score)
    for D,e in product(range(n+1),repeat=2):
        if D:
            best[D][e] = max(best[D][e],best[D-1][e])
        if e:
            best[D][e] = max(best[D][e],best[D][e-1])
        wanted = max([0]+[r for r in range(1,n+1)
                          if (n-r)%2 == 0 and r <= n*limit(Q(D,n),Q(e,n))])
        assert best[D][e] == wanted, (n,D,e,best[D][e],wanted)


def threshold_test():
    cells = list(product((0,1),repeat=2))
    affine = {tuple(int(a*l+b*c+k > 0) for l,c in cells)
              for a,b,k in product(range(-4,5),repeat=3)}
    assert len(affine) == 14
    distinct = []
    for x,y in product(product((0,1),repeat=4), repeat=2):
        rows = [(Q(1,4),l,c,a,b) for (l,c),a,b in zip(cells,x,y)]
        D,e,_,_ = measure(rows)
        if D and not e:
            assert x not in affine and y not in affine
            distinct.append((x,y))
    assert len(distinct) == 2


def fixed_members(weights):
    cells = [(0,0),(0,1),(1,0)] + [(1,1)]*(len(weights)-3)
    results = []
    for a,b in product(product((0,1),repeat=len(weights)),repeat=2):
        rows = [(Q(w,7),l,c,x,y) for w,(l,c),x,y in zip(weights,cells,a,b)]
        D,e,p,q = measure(rows)
        if e == 0 and 2*p < 1 < 2*q:
            results.append((D,p,q))
    return results


def check():
    assert fixed_members((1,1,1,4)) == []
    assert fixed_members((1,1,1,1,3)) == [(Q(4,7),Q(3,7),Q(4,7))]
    for i,j in product(range(11),repeat=2):
        D,e = Q(i,10),Q(j,10)
        changes,error,p,q = measure(example(D,e))
        assert changes <= D and error <= e
        assert 1-2*p == 2*q-1 == limit(D,e)
    for n in range(1,11):
        integer_test(n)
    threshold_test()


if __name__ == '__main__':
    check()
    print('PASS shared scenarios, joint errors and decision margins')
