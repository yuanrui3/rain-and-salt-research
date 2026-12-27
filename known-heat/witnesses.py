"""One pass for two contrast indices that witness the feasible interval."""
from fractions import Fraction as F


def certificate(initial,record):
    """Keep the whole cold trace and the selected zero-based contrast indices."""
    low,high = map(F,initial)
    if not 0<=low<=high:
        raise ValueError('invalid starting interval')
    a = b = None
    for j,(c,q,obs) in enumerate(record):
        c,q = F(c),F(q)
        if min(c,q)<0:
            raise ValueError('negative damping or thickness')
        if obs is not None:
            left,right = map(F,obs)
            if left>right:
                raise ValueError('reversed observation bounds')
            if left>q or right<0:
                return [j]
            if left>low:
                low,a = left,j
            if right<q and right<high:
                high,b = right,j
            if low>high:
                break
        # A strictly increasing transition preserves the two active constraints.
        low,high = [(x+c*min(q,x))/(1+c) for x in (low,high)]
    return sorted({i for i in (a,b) if i is not None})
