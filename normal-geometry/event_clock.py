"""Right-closed observation classes for known event delays."""
from bisect import bisect_left
from fractions import Fraction as Q
from math import ceil


def boundaries(limit,delays,step):
    if limit<0 or step<=0 or not delays or min(delays)<0:
        raise ValueError('Invalid observation problem')
    # A cut at zero preserves a distinct event exactly at the save.
    # A cut at the upper endpoint cannot create a new class.
    return sorted({step*k-d for d in delays
                   for k in range(ceil(Q(d,step)),ceil(Q(limit+d,step)))})


def encode(t,cuts):
    return bisect_left(cuts,t)


def decode(i,cuts,limit):
    if not 0<=i<=len(cuts):
        raise ValueError('Invalid event code')
    return cuts[i] if i<len(cuts) else limit
