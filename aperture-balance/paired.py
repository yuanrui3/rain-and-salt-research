"""Bound ratios with a fixed maximum unmatched fraction of angular weight."""
from fractions import Fraction as F
from pathlib import Path
import sys

from test_symmetry import CAPS
BASE = Path(__file__).resolve().parent.parent/'receiver'
sys.path.insert(0,str(BASE))
import cone


def partners(boxes):
    # Match by equality of integer enclosures after a half-turn, not by proximity.
    index = {key:i for i,key in enumerate(boxes)}
    assert len(index)==len(boxes)
    inv = [index[cone.neg(x),cone.neg(y),z] for x,y,z in boxes]
    assert all(inv[j]==i for i,j in enumerate(inv))
    return inv


def pair_extremes(p,inv,maximum):
    # Responses are reciprocals. Return the extreme single and paired averages.
    pick = max if maximum else min
    single = F(1,min(p) if maximum else max(p))
    pair = pick(F(a+p[j],2*a*p[j]) for i,(a,j) in enumerate(zip(p,inv)) if i<=j)
    return pair,single


def curves(g,upper):
    domain = list(cone.cells(g) if upper else cone.rays(g))
    inv = partners(domain)
    left,right = ([cone.projection(k,w) for w in domain] for k in (cone.A,cone.B))
    assert max(t[1] for _,_,t in left)<min(t[0] for _,_,t in right)
    aa = [(v[not upper],h[upper]) for v,h,_ in left]
    bb = [(v[upper],h[not upper]) for v,h,_ in right]
    best = {eta:(F(1),None) for eta in CAPS}
    for k in range(cone.N if upper else cone.N+1):
        p = [cone.denominator(k,v,h,not upper) for v,h in aa]
        q = [cone.denominator(k+int(upper),v,h,upper) for v,h in bb]
        a,x = pair_extremes(p,inv,True)
        b,y = pair_extremes(q,inv,False)
        assert a<=x and b>=y
        for eta in CAPS:
            value = ((1-eta)*a+eta*x)/((1-eta)*b+eta*y)
            if best[eta][0]<value:
                best[eta] = value,k
    return best
