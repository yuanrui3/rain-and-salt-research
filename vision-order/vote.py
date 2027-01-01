"""Exploratory threshold intervals for a stationary symmetric four-bit process."""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import sys

WORDS = tuple(product((0,1),repeat=4))
ONE = [w for w in WORDS if w[-1]]


def margins(w):
    a = [0]*4
    for latent in WORDS:
        j = sum(x!=y for x,y in zip(latent,latent[1:]))
        matches = sum(x==y for x,y in zip(latent,w))
        a[j] += (2*latent[-1]-1)*3**matches
    return tuple(a)


def scaled(coeff,q):
    n,d = q.numerator,q.denominator
    return sum(a*n**i*(d-n)**(3-i) for i,a in enumerate(coeff))


def crossing(coeff):
    converted = [sum(coeff[i]*comb(3-i,j-i) for i in range(j+1)) for j in range(4)]
    signs = [v>0 for v in converted if v]
    variations = sum(a!=b for a,b in zip(signs,signs[1:]))
    assert converted[-1]>0
    if not variations:
        return None
    if variations!=1 or signs[0]:
        raise ValueError(('unresolved variation',coeff,converted))
    lo,hi = 0,5000
    while hi-lo>1:
        mid = (lo+hi)//2
        sign = scaled(coeff,F(mid,10000))
        if sign==0:
            return mid,mid
        if sign<0:
            lo = mid
        else:
            hi = mid
    assert scaled(coeff,F(lo,10000))<0<scaled(coeff,F(hi,10000))
    return lo,hi


def check():
    ordered = {w:margins(w) for w in WORDS}
    count = {w:tuple(map(sum,zip(*(ordered[v] for v in WORDS
                   if (v[-1],sum(v))==(w[-1],sum(w)))))) for w in WORDS}
    brackets = []
    for name,group in [('ordered',ordered),('count',count)]:
        for w in ONE:
            complement = tuple(1-x for x in w)
            assert group[complement]==tuple(-x for x in group[w])
            bracket = crossing(group[w])
            print(name,''.join(map(str,w)),group[w],bracket,flush=True)
            if bracket:
                brackets.append(bracket)
    # Use the original recursion only after determining the intervals independently.
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import order
    marks = [(0,0)]+sorted(set(brackets))+[(5000,5000)]
    first = None
    for (_,lo),(hi,_) in zip(marks,marks[1:]):
        assert lo<hi
        q = F(lo+hi,20000)
        masses=order.model(q)
        forecast=order.predictors(masses,q)
        for group,name in ((ordered,'ordered'),(count,'count')):
            for w in WORDS:
                if name=='ordered':
                    assert scaled(group[w],q)==(masses[w][1]-masses[w][0])*512*q.denominator**3
                assert (forecast[name][w]>=F(1,2))==(scaled(group[w],q)>=0)
        changed = [''.join(map(str,w)) for w in WORDS
                   if (scaled(ordered[w],q)>=0)!=(scaled(count[w],q)>=0)]
        print('interior',lo,hi,q,changed,flush=True)
        if changed and first is None:
            first=q
    if first is not None:
        rows,words,mass,win=order.evaluate(first)
        print('first witness',first,words,mass,win)
        for name,row in rows.items():
            print(name,*(str(v) for v in row))
            print('decimal',*(round(float(v),8) for v in row))
    else:
        print('No differences detected in the open intervals sampled')


if __name__=='__main__':
    assert __debug__
    check()
