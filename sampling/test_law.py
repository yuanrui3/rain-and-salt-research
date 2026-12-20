"""Synthetic fixtures for the random assignment calculation."""
import math
import numpy as np
from law import statistics, family_counts, log_union, reduce_nights, EPS


def main():
    assert statistics(np.array([[1., -1.]]))[2] is None
    assert statistics(np.array([[EPS, EPS]]))[2] is None
    for sign in (1, -1):
        _, sd, (p, t, mask, rev) = statistics(np.full((4, 3), sign))
        assert sd == 0 and p == -math.inf and t is None
        assert not mask.any() and rev == 0
        _, _, (_, _, mask, rev) = statistics(sign*np.array([[0., EPS, -EPS, 1.]]))
        assert mask.tolist() == [True, True, True, False] and rev == 0
    # Only the assignment taking the negative value on every draw reverses.
    _, _, (p, _, mask, rev) = statistics(np.tile([-1.]+[4.]*7, (4,1)))
    assert rev == mask.sum() == 1 and mask.size == 4096
    assert math.log10(1/4096) <= p + 1e-8
    assert family_counts([[mask, mask]]) == (1, 4096)
    assert family_counts([[mask, mask], [mask]]) == (8191, 4096**2)
    assert family_counts([[mask, mask[::-1]]]) == (2, 4096)
    assert log_union([-math.inf, -math.inf]) == -math.inf
    assert abs(log_union([-900.]*10)+899) < 1e-12
    rare = np.tile([0.]+[1.]*7, (512,1))
    assert math.isfinite(statistics(rare)[2][0]) and statistics(rare)[2][0] < -400
    ids = np.arange(512)[:,None] % 16
    assert np.array_equal(reduce_nights(ids, 4).ravel(), [1.5,5.5,9.5,13.5])
    print('PASS ties, variance, rare events, overlap, log tails and fold grouping')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
