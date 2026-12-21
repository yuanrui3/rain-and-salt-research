"""Independent tiny cases. No material, model, fitted states or scores."""
from itertools import product
import numpy as np
from partition import optimize, suffix, decode, uniform, first_saving


def brute(ok):
    n = len(ok)
    candidates = []
    for cuts in product((False, True), repeat=n-1):
        stops = [i for i, bit in enumerate(cuts) if bit]+[n-1]
        start = 0
        bins = []
        key = []
        for end in stops:
            reps = [r for r in range(start, end+1)
                    if all(ok[i, r] for i in range(start, end+1))]
            if not reps:
                break
            bins.append((end, reps[0]))
            key.append((start, reps[0]))
            start = end+1
        else:
            candidates.append((len(bins), key[::-1], bins))
    return min(candidates)[2]


def test():
    total = 0
    # Include asymmetric relations, isolated acceptable islands and exact ties.
    for n in range(1, 5):
        for flags in product((False, True), repeat=n*n-n):
            ok = np.eye(n, dtype=bool)
            ok[~ok] = flags
            actual = optimize(ok)
            assert actual == brute(ok) and len(actual) == suffix(ok)
            assert ok[np.arange(n), decode(n, actual)].all()
            total += 1
    rng = np.random.default_rng(39)
    for n in (5, 7, 9):
        for _ in range(25):
            ok = rng.uniform(size=(n, n)) < .61
            np.fill_diagonal(ok, True)
            actual = optimize(ok)
            assert actual == brute(ok) and len(actual) == suffix(ok)
            total += 1
    assert uniform(7, 3) == [(1, 0), (3, 2), (6, 5)]
    for count in range(1, 219):
        values = decode(218, uniform(218, count))
        assert len(set(values)) == count
        width = len(bin(count-1)[2:]) if count > 1 else 0
        direct = next((n for n in range(1, 4097)
                       if 1+2*count+(n*width+7)//8 < n), None)
        assert direct == first_saving(count)
    print('PASS', total, 'exhaustive-partition checks, ties and all 218 storage counts')


if __name__ == '__main__':
    test()
