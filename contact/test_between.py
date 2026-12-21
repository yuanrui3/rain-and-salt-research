"""Check the interval certificate by the extrema of piecewise-linear envelopes."""
from fractions import Fraction as F
from itertools import product
from between import certify


def contains(parts, t):
    return any(x <= t <= y for x, y in parts)


def envelope(samples, k, t):
    low = max(l-k*abs(t-s) for s, l, _ in samples)
    high = min(u+k*abs(t-s) for s, _, u in samples)
    return low, high


def peak(samples, k, end):
    # Every extreme lies at a vertex, boundary or crossing of lines.
    # Include even crossings outside the active segment of a cone.
    points = {0, end}
    for t, _, _ in samples:
        points.add(t)
        lo, hi = envelope(samples, k, t)
        if lo > hi:
            return None
    for t, x, y in samples:
        for s, u, v in samples:
            for gap in (v-y, x-u):
                time = F(s+t)/2+gap/(2*k)
                if 0 <= time <= end:
                    points.add(time)
    return max(abs(level) for t in points for level in envelope(samples, k, t))


def examples():
    zero = ((0, 0, 0), (2, 0, 0))
    q, p = certify(zero, 0, 2, 20, 10, 0)
    assert q == ((0, F(1, 2)), (F(3, 2), 2)) and p == ((1, 1),)
    assert not certify(zero, 0, 2, 20, 10, 1)[1]
    three = zero+((1, 0, 0),)
    assert peak(three, F(24), 2) == 12
    assert not certify(three, 0, 2, 24, 10, 0)[1]
    assert certify(three, 0, 2, 20, 10, 0)[0] == ((0, 2),)
    # Separate readings bound opposite sides of the same interval.
    assert certify(((0, -4, 0), (2, 0, 4)), 0, 2, 1, 2, 0)[0] == ((0, 2),)
    # A bound violated at a known point cannot be repaired by an impossible zero.
    assert not certify(((1, 11, 11),), 0, 2, 1, 10, 0)[1]
    assert certify(((1, 1, 1),), 0, 2, 1, 2, 0)[1] == ((0, 0), (2, 2))
    for bad in ((), ((0, 0, 0), (1, 2, 2)), ((0, 1, 0),), ((3, 0, 1),)):
        try:
            certify(bad, 0, 2, 1, 1, 0)
        except ValueError:
            continue
        raise AssertionError(bad)


def exhaustive():
    # Integer knots and unit slope put every possible decision boundary
    # at an integer time. Half ticks check each open cell as well.
    n = impossible = 0
    for limits in product(((-2, -2), (-2, 0), (0, 0), (0, 2), (2, 2), (-3, 3)), repeat=3):
        rows = tuple((F(t), F(lo), F(hi)) for t, (lo, hi) in zip((0, 1, 4), limits))
        for b in (0, 1, 2):
            known = peak(rows, F(1), 4)
            if known is None:
                try:
                    certify(rows, 0, 4, 1, 2, b)
                except ValueError:
                    impossible += 1
                    continue
                raise AssertionError('accepted inconsistent readings')
            quiet, positions = certify(rows, 0, 4, 1, 2, b)
            assert (quiet == ((0, 4),)) == (known <= 2)
            assert all(x.denominator == 1 for interval in quiet+positions for x in interval)
            for tick in range(9):
                t = F(tick, 2)
                bounds = envelope(rows, F(1), t)
                assert contains(quiet, t) == (max(map(abs, bounds)) <= 2)
                added = peak(rows+((t, -b, b),), F(1), 4)
                assert contains(positions, t) == (added is not None and added <= 2)
                n += 1
    print('PASS', n, 'placement checks and', impossible, 'inconsistent designs')


if __name__ == '__main__':
    examples()
    exhaustive()
