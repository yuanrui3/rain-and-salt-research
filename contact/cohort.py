"""Decompose a change in mean error for two nested observation sets."""
from math import fsum, isfinite


def direction(delta):
    if not isfinite(delta):
        raise ValueError('Invalid change')
    return 'tie' if abs(delta) <= 1e-12 else ('up' if delta > 0 else 'down')


def split(early, late, first, last):
    """Return total, time on B, membership at start, time on A, membership at end."""
    first, last = set(first), set(last)
    if not last or not last <= first:
        raise ValueError('Require nonempty nested sets')
    if len(early) != len(late) or not first <= set(range(len(early))):
        raise ValueError('Misaligned site arrays')
    if any(not isfinite(row[i]) or row[i] < 0 for row in (early, late) for i in first):
        raise ValueError('Expected finite nonnegative errors')

    def mean(row, sites):
        return fsum(row[i] for i in sites) / len(sites)

    a0, b0 = mean(early, first), mean(early, last)
    a1, b1 = mean(late, first), mean(late, last)
    total = b1 - a0
    time_b, time_a = (fsum(late[i] - early[i] for i in sites) / len(sites)
                      for sites in (last, first))
    members0, members1 = b0 - a0, b1 - a1
    if max(abs(total - (time_b + members0)), abs(total - (time_a + members1))) > 1e-12:
        raise ArithmeticError('Change failed to reconstruct')
    return total, time_b, members0, time_a, members1
