"""Common-scale feasibility under four opposed calibration lights."""

from slopes import interval, sequence


def _pair(a, b, domain):
    lo, hi = domain
    # Each of three intervals for k*p must meet the other two.
    left = max((a[0]+b[0])/8, a[0]/(4-3*lo), b[0]/(4+3*hi))
    right = min((a[1]+b[1])/8, a[1]/(4-3*hi), b[1]/(4+3*lo))
    return (left, right) if left <= right else None


def _slope(k, a, b, domain):
    return max(domain[0], (4-a[1]/k)/3, (b[0]/k-4)/3)


def solve(readings, box):
    """Return two pair ranges and an optional (joint range, witness) tuple."""
    p, q = map(interval, sequence(box, 2))
    if min(p+q) < -1 or max(p+q) > 1:
        raise ValueError('slope domain')
    a, b, c, d = map(interval, sequence(readings, 4))
    if min(a+b+c+d) <= 0:
        raise ValueError('positive readings required')
    x, y = _pair(a, b, p), _pair(c, d, q)
    if x is None or y is None or max(x[0], y[0]) > min(x[1], y[1]):
        return x, y, None
    k = max(x[0], y[0])
    return x, y, ((k, min(x[1], y[1])), (k, _slope(k, a, b, p), _slope(k, c, d, q)))
