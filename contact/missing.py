"""Exact directional response range from three labelled calibration readings."""

from paired import _pair
from slopes import interval, sequence


def predict(observed, box, missing):
    if type(missing) is not int or missing not in range(4):
        raise ValueError('one excluded index')
    if (not isinstance(observed, dict) or any(type(i) is not int for i in observed)
            or set(observed) != set(range(4))-{missing}):
        raise ValueError('only the three other readings required')
    spans = tuple(map(interval, sequence(box, 2)))
    if any(a < -1 or b > 1 for a, b in spans):
        raise ValueError('slope limits')
    data = {i: interval(obs) for i, obs in observed.items()}
    if any(a <= 0 for a, _ in data.values()):
        raise ValueError('positive intensity')
    axis = missing//2
    j = 2*(1-axis)
    limits = _pair(data[j], data[j+1], spans[1-axis])
    if limits is None:
        return None
    s, t = spans[axis]
    if missing % 2 == 0:
        s, t = -t, -s
    c, d = data[missing ^ 1]
    lo = max(limits[0], c/(4-3*s))
    hi = min(limits[1], d/(4-3*t))
    if lo > hi:
        return None
    return max(8*lo-d, (4+3*s)*lo), min(8*hi-c, (4+3*t)*hi)
