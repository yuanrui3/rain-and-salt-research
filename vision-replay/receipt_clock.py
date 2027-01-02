"""Two start-time inequalities on invented ordered receipts only.

Inputs are candidate buffer starts in receipt order. They cannot be inferred
from the order of camera-state messages. No vehicle or log interface.
"""
from bisect import bisect_left, bisect_right

HALF_PERIOD = 25_000_000


def _checked(value):
    if type(value) is not int or value <= 0:
        raise ValueError('positive integer nanoseconds required')
    return value


def _sequence(samples):
    if type(samples) is not tuple or not samples:
        raise ValueError('nonempty receipt tuple required')
    for t in samples:
        _checked(t)
    if any(a >= b for a, b in zip(samples, samples[1:])):
        raise ValueError('starts must increase strictly in receipt order')


def selected(previous_extra, main, extra):
    """Indices for a single successful step, assuming all candidates arrived."""
    _checked(previous_extra)
    _sequence(main)
    _sequence(extra)
    if extra[0] <= previous_extra:
        raise ValueError('extra sequence must follow previous extra receipt')
    # The main comparison includes equality. The extra comparison excludes it.
    i = bisect_left(main, previous_extra + HALF_PERIOD)
    if i == len(main):
        raise ValueError('no eligible main receipt')
    j = bisect_right(extra, main[i] - HALF_PERIOD)
    if j == len(extra):
        raise ValueError('no eligible extra receipt')
    return i, j
