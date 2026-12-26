"""Intersect strict score inequalities on a closed weight domain."""
from fractions import Fraction as Q

EPS = Q(1,10**12)


def interval(rows,preference):
    """Each pair gives compact minus full in rain-first and cold-first order."""
    if preference not in ('lower','higher'):
        raise ValueError('Unknown preference')
    sign = 1 if preference=='lower' else -1
    left,right = Q(0),Q(1)
    seen = False
    at_zero = at_one = True
    impossible = False
    for rain,cold in rows:
        if any(type(v) not in (int,Q) for v in (rain,cold)):
            raise ValueError('Use exact differences')
        seen = True
        at_zero &= sign*cold < -EPS
        at_one &= sign*rain < -EPS
        slope = sign*(rain-cold)
        intercept = sign*cold+EPS
        if slope>0:
            right = min(right,-intercept/Q(slope))
        elif slope<0:
            left = max(left,-intercept/Q(slope))
        elif intercept>=0:
            impossible = True
    if not seen:
        raise ValueError('Missing origins')
    if impossible or left>=right:
        return None
    return left,right,at_zero,at_one
