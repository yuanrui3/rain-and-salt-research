"""Synthetic query enumeration and finite memory controls."""
from bisect import bisect_right
from itertools import combinations
from math import comb

from storage import sequence


def replay(rain, k, j):
    source = 3
    downstream = removed = 0
    for time, amount in enumerate(rain,1):
        source += amount
        transferred = max(0,source-3)
        source -= transferred
        downstream += transferred
        assert downstream <= k
        if time == j:
            removed = downstream
            downstream = 0
    assert source == 3 and removed+downstream == k
    return downstream


def bits(count):
    return (count-1).bit_length()


def check(n,k):
    upstream, answers = set(),set()
    for ticks in combinations(range(1,n+1),k):
        rain = tuple(int(t in ticks) for t in range(1,n+1))
        upstream.add(sequence(3,rain))
        y = tuple(replay(rain,k,j) for j in range(n+1))
        assert y[0] == k and y[-1] == 0
        assert all(y[j] == k-sum(rain[:j]) for j in range(n+1))
        assert tuple(a-b for a,b in zip(y,y[1:])) == rain
        answers.add(y)
        for d in range(1,k+2):
            stamps = ticks[d-1::d]
            for j,actual in enumerate(y):
                low = d*bisect_right(stamps,j)
                high = min(k,low+d-1)
                assert low <= k-actual <= high
                assert abs(2*actual-(2*k-low-high)) <= d-1
    assert len(upstream) == 1 and len(answers) == comb(n,k)
    for j in range(n+1):
        assert {k-y[j] for y in answers} == set(range(max(0,k-n+j),min(j,k)+1))
    return len(answers)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    assert bits(comb(24,12)) == 22 and bits(13) == 4
    assert bits(1)==0 and bits(16)==4
    count = sum(check(n,k) for n in range(1,9) for k in range(1,n+1))
    print(count,'nonempty binary storm patterns verified')
