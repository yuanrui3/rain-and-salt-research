"""Verify profile witnesses and compare bounds with exhaustive small cases."""
from itertools import product, combinations
from fractions import Fraction as Q
from profile import bounds, witnesses


def score(h):
    n = len(h)
    sum_h = sum(h)
    norm = sum(abs(n*x-sum_h) for x in h)
    return Q(sum((a-b)**2 for a,b in zip(h,h[1:])) * n**4, (n-1)*norm**2)


def dual(s):
    # Dot a centred sign vector with each unit step basis function.
    n = len(s)
    return sum((n*sum(s[i:]) - (n-i)*sum(s))**2 for i in range(1,n))


def check():
    for n in range(4,14):
        lo,hi = bounds(n)
        peak = max(dual(s) for s in product((-1,1), repeat=n))
        assert lo == Q(n**4,(n-1)*peak)
        spikes = [[int(i==a)-int(i==b) for i in range(n)]
                  for a,b in combinations(range(n),2)]
        assert hi == max(map(score,spikes))
        if n%2 == 0:
            binary = [score([int(i in inds) for i in range(n)])
                      for inds in combinations(range(n),n//2)]
            assert (min(binary), max(binary)) == (Q(4,n-1),4)
    for n in (*range(4,101),4950,4951):
        assert tuple(map(score,witnesses(n))) == bounds(n)
        if n%2 == 0:
            step = [-1]*(n//2) + [1]*(n//2)
            alternate = [-1,1]*(n//2)
            assert score(alternate)/score(step) == n-1
    print('PASS sign vectors, spikes and binary permutations through 13, 99 witness pairs')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
