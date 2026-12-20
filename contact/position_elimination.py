"""Independently project all compatible explanations onto d = t - u."""
from fractions import Fraction as Q


def project(left, right):
    # Lower and upper lines in d bound u. Initially u,t are both in [0,1].
    lower = [(0, 0), (-1, 0)]
    upper = [(0, 1), (-1, 1)]
    conditions = []
    for (l, m, a), (r, n, b) in zip(left, right, strict=True):
        # -a-b <= l-r + m*d + (m-n)*u <= a+b.
        if m == n:
            conditions.extend([(m, r-l+a+b), (-m, l-r+a+b)])
        else:
            coeff = Q(-m, m-n)
            centre = Q(r-l, m-n)
            spread = Q(a+b, abs(m-n))
            lower.append((coeff, centre-spread))
            upper.append((coeff, centre+spread))
    for p, q in lower:
        for x, y in upper:
            conditions.append((p-x, y-q))
    lo, hi = Q(-1), Q(1)
    for slope, intercept in conditions:
        if slope > 0:
            hi = min(hi, Q(intercept, slope))
        elif slope < 0:
            lo = max(lo, Q(intercept, slope))
        elif intercept < 0:
            return None
    return (lo, hi) if lo <= hi else None


def width(reports):
    return max(abs(end) for left in reports for right in reports
               for end in (project(left, right) or ()))
