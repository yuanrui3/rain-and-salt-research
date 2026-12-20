"""Exact common threshold interval for prescribed rounding outcomes."""
from fractions import Fraction as F


def threshold_band(ranges):
    """Each (low, high, code) gives the extrema of the pre-quantized value.

    Values are in code units. The returned interval is open on the left
    and closed on the right. A reversed or zero-width interval is empty.
    """
    lower, upper = [], []
    for low, high, code in ranges:
        if type(code) is not int or not 0 <= code <= 255:
            raise ValueError('invalid target')
        if not isinstance(low, F) or not isinstance(high, F) or not 0 <= low <= high <= 255:
            raise ValueError('invalid range')
        lower.append(high - code - F(1, 2))
        upper.append(low - code + F(1, 2))
    if not lower:
        raise ValueError('no readings')
    return max(lower), min(upper)


def guaranteed(ranges, radius):
    """All threshold shifts in [-radius, radius] must keep every code."""
    if not isinstance(radius, F) or radius < 0:
        raise ValueError('invalid radius')
    lower, upper = threshold_band(ranges)
    return lower < -radius and radius <= upper
