"""Exact phase geometry of fixed-label rounding on a common grid."""
from fractions import Fraction as F
from bisect import bisect_right

HALF = F(1,2)


def scale(brackets,b):
    if not isinstance(b,int) or b<0 or not brackets:
        raise ValueError('expected brackets and nonnegative precision')
    rows = []
    for l,t,h in brackets:
        if not 0<=l<t<=h<=1:
            raise ValueError('invalid bracket')
        rows.append(tuple(F(x)*(1<<b) for x in (l,t,h)))
    return rows


def cells(rows):
    cuts = {F(0),F(1)}
    for l,t,h in rows:
        cuts.update(((l+HALF)%1,t%1,(h+HALF)%1))
    edges = sorted(cuts)
    for a,b in zip(edges,edges[1:]):
        yield a,F(0)
        yield (a+b)/2,b-a


def arc(l,t,h,p):
    boundary = t+(p-t)%1-HALF
    return l<boundary<=h


def measure(brackets,b,check=None):
    rows = scale(brackets,b)
    length,any_ok,all_ok = F(0),False,True
    for p,width in cells(rows):
        valid = [arc(l,t,h,p) for l,t,h in rows]
        if check is not None:
            check(p,valid)
        ok = all(valid)
        if p==0:
            zero = ok
        any_ok |= ok
        all_ok &= ok
        if ok:
            length += width
    return zero,length,any_ok,all_ok


def replay(nights,brackets,b):
    thresholds = [t for _,t,_ in brackets]
    assert thresholds==sorted(set(thresholds))
    d = 1<<b
    def code(x):
        return bisect_right(thresholds,x)
    def rounded(x):
        return F((F(x)*d+HALF)//1,d)
    shifted = changes = merged = 0
    for pair in nights:
        a,c = [[code(rounded(x)) for x in arm] for arm in pair]
        shifted += sum(code(x)!=code(rounded(x)) for arm in pair for x in arm)
        changes += (a[0]!=a[1])+(c[0]!=c[1])
        merged += sum(x==y for x,y in zip(a,c,strict=True))
    return shifted,changes,merged
