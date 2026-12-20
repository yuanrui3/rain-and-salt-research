"""Attainable changes under a bound on how many schedule pairings can differ."""
from fractions import Fraction as Q

TIE = Q(1,10**10)


def sign(x):
    return int(x>TIE) - int(x < -TIE)


def _inputs(first, second):
    a, b = tuple(map(Q,first)),tuple(map(Q,second))
    if not a or len(a)!=len(b):
        raise ValueError('expected nonempty paired differences')
    return a,b


def limits(first, second):
    """Emit the mean differences and selected indices attaining each bound."""
    a,b = _inputs(first,second)
    n = len(a)
    changes = [v-u for u,v in zip(a,b,strict=True)]
    low = sorted((i for i,x in enumerate(changes) if x<0),key=changes.__getitem__)
    high = sorted((i for i,x in enumerate(changes) if x>0),key=lambda i:-changes[i])
    lo = hi = sum(a)
    for k in range(n+1):
        if k and k<=len(low):
            lo += changes[low[k-1]]
        if k and k<=len(high):
            hi += changes[high[k-1]]
        yield lo/n,hi/n,tuple(low[:k]),tuple(high[:k])


def exact_counts(first, second):
    """Minimum and maximum for every exact count, without sorting changes."""
    a,b = _inputs(first,second)
    records = [(Q(0),Q(0))]
    for u,v in zip(a,b,strict=True):
        nxt = []
        for k in range(len(records)+1):
            options = []
            if k < len(records):
                lo,hi = records[k]
                options.append((lo+u,hi+u))
            if k:
                lo,hi = records[k-1]
                options.append((lo+v,hi+v))
            nxt.append((min(z[0] for z in options),max(z[1] for z in options)))
        records = nxt
    return [(l/len(a),h/len(a)) for l,h in records]


def crossing(first, second):
    """Return the initial direction and first loss and reversal witnesses.

    A witness is a tuple of zero-based indices. None means inapplicable for
    an initial tie or unreachable for an initial strict comparison.
    """
    a,b = _inputs(first,second)
    start = sign(sum(a)/len(a))
    loss = reversal = None
    lower = upper = sum(a)/len(a)
    for direct, (lo,hi,left,right) in zip(exact_counts(a,b),limits(a,b),strict=True):
        lower,upper = min(lower,direct[0]),max(upper,direct[1])
        if (lo,hi) != (lower,upper):
            raise ArithmeticError('inconsistent extrema')
        if not start:
            continue
        value,indices = (lo,left) if start>0 else (hi,right)
        if sign(value)!=start and loss is None:
            loss = indices
        if sign(value)==-start and reversal is None:
            reversal = indices
    return start,loss,reversal
