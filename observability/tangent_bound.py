"""Upper bound on the absolute contribution of a projected suffix."""
from math import atan2, hypot, pi, sin


def integral(s, a, b):
    if not 0 <= a <= b <= pi/2:
        raise ValueError('expected increasing cumulative budgets in [0,pi/2]')
    x,y,z = s
    beta = atan2(hypot(x,y),abs(z))
    m = min(b,max(a,pi/2-beta))
    curved = 2*sin(beta+(a+m)/2)*sin((m-a)/2)
    return hypot(x,y,z)*(curved+(b-m))
