"""Recount the exact gate/rounding experiment by pair, then by schedule."""
from fractions import Fraction as Q
from math import sqrt, fsum
from itertools import product


def code(x):
    # Integer division on the numerator and denominator of the exact input.
    n,den = x.numerator,x.denominator
    return Q((510*n+den)//(2*den),255)


def closed(depth):
    # A closed coverage gate needs a code <= 10. At 10.5 the code is 11.
    if depth>=Q(5,4):
        return False
    return 170*(48*depth**2/25-128*depth**3/125)<7


def stats(values):
    return len([x for x in values if x]),sqrt(fsum(float(x)**2 for x in values)/len(values))


def verify(records,result):
    states,why,thickness,factors = result
    assert len(records)>0 and len(records)%2==0
    for band in ('first','second','outside','all'):
        rows = [(a,b) for k,a,b,g in records if band=='all' or k==band]
        counts = states[band]
        ice = {i for i,(a,b) in enumerate(rows) if a[1]!=b[1]}
        rime = {i for i,(a,b) in enumerate(rows) if a[2]!=b[2]}
        assert [counts[k] for k in ('total','depth','rime','either','both')]==[
            len(rows),len(ice),len(rime),len(ice|rime),len(ice&rime)]
    changed = [(a[3],b[3],g) for k,a,b,g in records if a[1:3]!=b[1:3]]
    assert why['same']==sum(x==y for x,y,g in changed)
    for closed,tied in product((False,True),repeat=2):
        n = sum(x!=y and (g==0)==closed and (code(x)==code(y))==tied for x,y,g in changed)
        assert why['closed' if closed else 'open','tied' if tied else 'different']==n
    assert len(factors)==4
    for key,reported in [(None,thickness),*factors.items()]:
        def project(row):
            _,a,b,g = row
            if key is None:
                return a[1],b[1]
            byte,opened = key
            return tuple((1 if opened else g)*(code(s[3]) if byte else s[3]) for s in (a,b))
        branches,pairs = [],[]
        for i in range(0,len(records),2):
            we,wl = project(records[i])
            de,dl = project(records[i+1])
            branches.extend((wl-we,dl-de))
            pairs.append((wl-dl)-(we-de))
        for (n,r),v in zip(reported,(branches,pairs),strict=True):
            count,rms = stats(v)
            assert n==count and abs(r-rms)<=1e-12
