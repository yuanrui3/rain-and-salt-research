"""Independent O1ah check by affine moments and probability convolution."""
from fractions import Fraction as F


def oracle(case, p, gap, t, method):
    """Return (expected Brier loss, alarm probability) or None without support.

    t is the integer anchor in seconds. gap is the missing half-second tick,
    or None for a complete observation schedule.
    """
    if case not in ('event', 'clear', 'artifact'):
        raise ValueError('unknown signal')
    if method not in ('current', 'persistence', 'history', 'fallback'):
        raise ValueError('unknown rule')
    if type(t) is not int or not 3 <= t <= 8:
        raise ValueError('invalid anchor')
    if type(p) not in (F, int) or p not in (0, F(1, 8), F(1, 4), F(1, 2)):
        raise ValueError('expected an exact design probability')
    p = F(p)
    available = set(range(3, 17))
    if gap is not None:
        if type(gap) is not int or gap not in available:
            raise ValueError('invalid gap')
        available.remove(gap)

    now = 2*t
    history = set(range(now-3, now+1))
    if method == 'fallback':
        method = 'history' if history <= available else 'current'
    required = {'current': {now}, 'persistence': {now-1, now}, 'history': history}
    if not required[method] <= available:
        return None

    # Express each forecast as an intercept plus a weighted sum of noisy bits.
    # Persistence needs the current receipt but gives the current bit no weight.
    if method == 'history':
        offset = F(0)
        weights = {now: F(27, 65), now-1: F(18, 65),
                   now-2: F(12, 65), now-3: F(8, 65)}
    else:
        offset = p
        index = now if method == 'current' else now-1
        weights = {index: 1-2*p}

    # 5.5 s is the last obstructed sample. The 6 s artifact never changes truth.
    truth = int(case == 'event' and t <= 5)
    mean, variance = offset, F(0)
    law = {offset: F(1)}
    for tick, weight in weights.items():
        bit = (case == 'event' and tick <= 11) or (case == 'artifact' and tick == 12)
        q = 1-p if bit else p
        mean += weight*q
        variance += weight**2 * q*(1-q)
        updated = {}
        for score, mass in law.items():
            for value, prob in ((score, 1-q), (score+weight, q)):
                updated[value] = updated.get(value, F(0)) + mass*prob
        law = updated
    if sum(law.values()) != 1:
        raise ArithmeticError('probability mass lost')
    alarm = sum((mass for score, mass in law.items() if 2*score >= 1), F(0))
    return (mean-truth)**2 + variance, alarm
