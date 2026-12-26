"""Strict side certification and exact integrated substitutions."""
from collections import defaultdict
from fractions import Fraction as Q


class Ambiguous(ArithmeticError):
    pass


def records(edges):
    if (len(edges)<2 or edges[0]!=0 or edges[-1]!=1
        or not all(isinstance(v,Q) for v in edges)):
        raise ValueError('Expected exact boundaries on the unit interval')
    table = []
    for left,right in zip(edges,edges[1:]):
        if not left<right:
            raise ValueError('Empty record')
        table.append((right,(left+right)/2))
    return table


def integrals(edges,cuts,steps,n_times):
    table = records(edges)
    if len(cuts)!=len(steps) or n_times<=0:
        raise ValueError('Invalid input dimensions')
    unequal = defaultdict(Q)
    ambient = defaultdict(Q)
    decisions = {}
    previous = Q(0)
    i = 0
    for (lo,hi),changes in zip(cuts,steps,strict=True):
        if not previous<lo<=hi<1 or not isinstance(lo,Q) or not isinstance(hi,Q):
            raise ValueError('Invalid cut')
        previous = hi
        while table[i][0]<lo:
            i += 1
        l = edges[i]
        r,m = table[i]
        if not l<lo<=hi<r:
            raise ValueError('Cannot certify interior switch')
        if not changes:
            raise ValueError('Empty substitution')
        if lo<=m<=hi:
            raise Ambiguous((i,min(k for k,a,b in changes),lo,hi))
        x = (lo+hi)/2
        for k,a,b in changes:
            if not 0<=k<n_times or (i,k) in decisions or a==b:
                raise ValueError('Not a single switch')
            use_left = m<lo
            decisions[i,k] = int(use_left)
            source,target = (b,a) if use_left else (a,b)
            unequal[source,target] += r-x if use_left else x-l
            ambient[source,target] += (x-l)*(r-x)/(r-l)
    assert unequal.keys()==ambient.keys()
    assert all(0<ambient[k]<=v<=2*ambient[k] for k,v in unequal.items())
    return dict(unequal),dict(ambient),decisions
