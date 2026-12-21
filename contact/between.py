"""Exact coverage of a time window under a supplied scalar rate limit."""
from fractions import Fraction as F


def rational(x):
    if type(x) not in (int, F):
        raise ValueError('use integer or rational times, levels and rates')
    return F(x)


def merge(pieces):
    out = []
    for lo, hi in sorted(pieces):
        if hi < lo:
            continue
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(hi, out[-1][1]))
        else:
            out.append((lo, hi))
    return tuple(out)


def cutoff(rows, a, c, k, threshold, side):
    parts = []
    for t, lo, hi in rows:
        radius = (threshold-(hi if side == 1 else -lo))/k
        if radius >= 0:
            parts.append((max(a, t-radius), min(c, t+radius)))
    return merge(parts)


def gaps(covered, a, c):
    # Return closures of open gaps, needed only for their extrema.
    cursor = a
    for lo, hi in covered:
        if cursor < lo:
            yield cursor, lo
        cursor = hi
    if cursor < c:
        yield cursor, c


def certify(observations, start, stop, rate, threshold, extra):
    """Return the quiet set and the decisive placement set as closed intervals."""
    a, c, k, T, b = map(rational, (start, stop, rate, threshold, extra))
    rows = tuple(tuple(map(rational, row)) for row in observations)
    if not (rows and a < c and k > 0 and 0 <= b <= T):
        raise ValueError('invalid design')
    if not all(a <= t <= c and lo <= hi for t, lo, hi in rows):
        raise ValueError('invalid reading')
    for t, lo, _ in rows:
        if any(lo > u+k*abs(t-s) for s, _, u in rows):
            raise ValueError('no compatible history')
    upper = cutoff(rows, a, c, k, T, 1)
    lower = cutoff(rows, a, c, k, T, -1)
    quiet = merge((max(x, y), min(u, v)) for x, u in upper for y, v in lower)
    unknown = tuple(gaps(quiet, a, c))
    positions = ((a, c),)
    if unknown:
        r = (T-b)/k
        positions = merge([(max(a, unknown[-1][1]-r), min(c, unknown[0][0]+r))])
    # A contradictory observation is not a certificate. Remove open
    # forbidden intervals, keeping their boundary instants.
    for t, lo, hi in rows:
        exclusion = (max(lo, -hi)-b)/k
        if exclusion > 0:
            positions = merge(piece for left, right in positions for piece in (
                (left, min(right, t-exclusion)), (max(left, t+exclusion), right)))
    return quiet, positions
