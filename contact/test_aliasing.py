"""Finite periodic gaps, with all observation phases counted once."""
from math import gcd
from sampling import estimates


def count(lo, hi, first, last, d, k):
    assert lo <= first <= last <= hi and d > 0 and k > 0
    assert (last - first) % d == 0
    if k % d == 0:
        # Each representative begins a distinct run of sampled holes.
        hits = 0
        for a in range(first, min(first + k, last + 1), d):
            b = a + ((last - a) // k) * k
            hits += a - k >= lo and b + k <= hi
        return hits
    left = max(0, (lo + k - first + d - 1) // d)
    right = min((last - first) // d, (hi - k - first) // d)
    return min(max(0, right - left + 1), k // gcd(k, d))


def check(lo, hi, first, last, d, k):
    holes = set(range(first, last + 1, d))
    observed = sum(estimates((t, t not in holes, False)
                             for t in range(lo + phase, hi + 1, k))[3]
                   for phase in range(k))
    assert observed == count(lo, hi, first, last, d, k), (
        lo, hi, first, last, d, k, observed)
    return observed


if __name__ == '__main__':
    for d in range(1, 10):
        for k in range(1, 20):
            for n in (1, 2, 5, 23):
                for left in (0, k - 1, k, k + 2):
                    for right in (0, k - 1, k, k + 1):
                        start = 37 + left
                        end = start + (n - 1) * d
                        check(37, end + right, start, end, d, k)
    assert [check(0, 359, 18, 351, 9, k)
            for k in (8, 9, 10, 16, 33, 50)] == [8, 0, 10, 16, 11, 29]
    assert check(0, 360, 18, 351, 9, 9) == 1
