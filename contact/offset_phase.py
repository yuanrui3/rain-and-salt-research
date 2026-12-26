"""Common phase sweep over a 2 x 2 x sites x 4 scaled rational array."""
from fractions import Fraction as Q
from collections import defaultdict
import numpy as np


def sweep(values):
    if values.ndim!=4 or values.shape[:2]!=(2,2) or values.shape[-1]!=4:
        raise ValueError('Expected two settings, two branches and four channels')
    events = defaultdict(list)
    delta = np.zeros(values.shape[2:],dtype=np.int64)
    for (i,j,site,channel),x in np.ndenumerate(values):
        v = Q(x)
        if not 0<=v<=255:
            raise ValueError('Scaled code outside byte range')
        k = int(v)
        sign = 1 if i==j else -1
        delta[site,channel] += sign*k
        if k!=v:
            events[1+k-v].append((site,channel,sign))
    start = Q(0)
    for stop in sorted(events):
        yield start,stop,delta.copy()
        for i,j,sign in events[stop]:
            delta[i,j] += sign
        start = stop
    yield start,Q(1),delta.copy()


def intersection(a,b):
    # Inputs partition the same phase axis and carry integer joint counts.
    i = j = 0
    passed = Q(0)
    failure = None
    while i<len(a) and j<len(b):
        l,r,x = a[i]
        u,v,y = b[j]
        left,right = max(l,u),min(r,v)
        assert right>left
        if min(x,y)>=37:
            passed += right-left
        elif failure is None:
            failure = (left,right)
        i += int(r<=v)
        j += int(v<=r)
    assert i==len(a) and j==len(b)
    return passed,failure
