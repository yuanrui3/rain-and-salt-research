"""Identity and ordering sensitivity on a fixed synthetic block grid."""
from fractions import Fraction
from math import comb
import numpy as np


def law(w, l):
    # Independently count sequences with each possible number of wins and losses.
    counts = [0]*41
    for i in range(21):
        for j in range(21-i):
            choices = comb(20, i)*comb(20-i, j)
            counts[20+i-j] += choices*w**i*l**j*(20-w-l)**(20-i-j)
    total = 20**20
    assert sum(counts) == total
    assert sum((k-20)*v for k, v in enumerate(counts)) == (w-l)*total
    below = Fraction(sum(counts[:20]), total)
    tie = Fraction(counts[20], total)
    k = next(k for k in range(41) if 40*sum(counts[:k+1]) >= total)
    assert (k > 20) == (below+tie < Fraction(1, 40))
    return k-20, below, tie


def check():
    rows = [(0, 1, .0, .011529), (1, 0, .021494, .037304),
            (2, -1, .046534, .048932), (8, -4, .127521, .117142)]
    for k, tenth, p, q in rows:
        endpoint, neg, tie = law(k+4, k)
        assert endpoint == tenth and round(float(neg), 6) == p and round(float(tie), 6) == q

    draws = np.random.Generator(np.random.PCG64(281226)).integers(20, size=(10000, 20), dtype=np.int64)
    weight = np.stack([(draws == i).sum(axis=1) for i in range(20)], axis=1)
    witnesses = {(8, 2): (8, 297, 239), (10, 3): (15, 284, 242)}
    changed = tested = 0
    crossed = set()
    for w in range(1, 21):
        for l in range(min(w, 21-w)):
            exact, neg, tie = law(w, l)
            base = np.array([1]*w + [-1]*l + [0]*(20-w-l))
            rotations = np.stack([np.roll(base, k) for k in range(20)])
            sums = weight @ rotations.T
            low, high = np.partition(sums, (249, 250), axis=0)[249:251]
            # In units of 1/400, because one unit of sum means .1 payoff.
            limit = low + 39*high
            tested += 1
            changed += int(limit.min() != limit.max())
            if limit.min() <= 0 < limit.max():
                crossed.add((w, l))
                assert exact == 0
                k, before, after = witnesses[w, l]
                for shift, count, endpoint in [(0, before, 0), (k, after, 1)]:
                    ordered = np.sort(rotations[shift][draws].sum(axis=1))
                    assert (ordered <= 0).sum() == count
                    assert np.all(ordered[249:251] == endpoint)
                    assert limit[shift] == 40*endpoint
            if (w, l) == (8, 2):
                assert round(float(neg+tie), 6) == .028915
    assert (tested, changed) == (110, 22) and crossed == set(witnesses)


if __name__ == '__main__':
    check()
    print('PASS paired gains and all 2200 cyclic orderings')
