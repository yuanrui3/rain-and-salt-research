"""Exact gain-ratio constraints for two independently rounded histories."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
from ring_phase import build
from ring_codes import L,U,FREE,code
from ring_reference import shared
from ring_margin import RATIOS,certificate

LO,HI = FREE
ALL = RATIOS+[HI/LO]


def encode(p,m):
    assert min(p)>0 and max(p)*HI*U<1
    # Two times the lower and upper code-space slopes, common denominator.
    return [(198*m*x.numerator,202*m*x.numerator,100*x.denominator) for x in p]


def ascend(a,b,m,r):
    g = h = LO
    for _ in range(2+len(a)*m):
        s,t = g,h
        i,j = g.numerator,g.denominator
        k,l = h.numerator,h.denominator
        for (x,u,d),(y,v,e) in zip(a,b,strict=True):
            target = max((x*i+d*j)//(2*d*j),(y*k+e*l)//(2*e*l))
            z = 2*target-1
            if z*d*j>u*i:
                s = max(s,F(z*d,u))
            if z*e*l>v*k:
                t = max(t,F(z*e,v))
        if max(s,t)>HI:
            return None
        s,t = max(s,t/r),max(t,s/r)
        if (s,t)==(g,h):
            return g,h
        g,h = s,t
    raise AssertionError('increasing code bound')


def descend(a,b,m,r):
    # Each upper cut is a supremum and a bit indicating attainability.
    p = q = (HI,True)
    for _ in range(2+len(a)*m):
        s,t = p,q
        g,closed = p
        h,included = q
        i,j = g.numerator,g.denominator
        k,l = h.numerator,h.denominator
        for (x,u,d),(y,v,e) in zip(a,b,strict=True):
            left = (u*i+d*j-int(not closed))//(2*d*j)
            right = (v*k+e*l-int(not included))//(2*e*l)
            edge = 2*min(left,right)+1
            if x*i>=edge*d*j:
                s = min(s,(F(edge*d,x),False))
            if y*k>=edge*e*l:
                t = min(t,(F(edge*e,y),False))
        if min(s,t)<(LO,True):
            return False
        s,t = min(s,(t[0]*r,t[1])),min(t,(s[0]*r,s[1]))
        if (s,t)==(p,q):
            return True
        p,q = s,t
    raise AssertionError('decreasing code bound')


def solve(a,b,m,r):
    x,y = encode(a,m),encode(b,m)
    found = ascend(x,y,m,r)
    assert descend(x,y,m,r)==(found is not None)
    if found is None:
        return False
    g,h = found
    assert LO<=min(g,h)<=max(g,h)<=min(HI,r*min(g,h))
    for u,v in zip(a,b,strict=True):
        c = code(max(u*g,v*h)*L,m)
        for z in (u*g,v*h):
            value = max(z*L,F(2*c-1,2*m))
            assert z*L<=value<=z*U and code(value,m)==c
    return True


def exhaustive(a,b,m,r,closed=False):
    # Enumerate every possible common output tuple and intersect its gain
    # rectangle with the ratio wedge at its two nearest lower endpoints.
    def cell(p,codes):
        lower = max(LO,max(F(2*c-1,2*m)/(x*U) for c,x in zip(codes,p)))
        edge = min(F(2*c+1,2*m)/(x*L) for c,x in zip(codes,p))
        return lower,min((HI,True),(edge,closed))
    for codes in product(range(m+1),repeat=len(a)):
        g,s = cell(a,codes)
        h,t = cell(b,codes)
        if (max(g,h/r),True)<=s and (max(h,g/r),True)<=t:
            return True
    return False


def controls():
    last = F(1,2)/(U*HI)
    high,low = F(3,4),F(1,4)
    assert ascend(encode([last],1),encode([high],1),1,F(1))==(HI,HI)
    tie = F(1,2)/(L*LO)
    assert exhaustive([tie],[low],1,F(1),True)
    assert not solve([tie],[low],1,F(1))
    # Additional boundary stress test after collecting the panels. A code
    # match requires g >= 1.01 and h < 1, so equality cannot be admitted.
    r = F(101,100)
    a,b = [F(1,2)/(U*r),low],[high,F(1,2)/L]
    assert exhaustive(a,b,1,r,True) and not exhaustive(a,b,1,r)
    for x,y in ((a,b),(b,a)):
        assert not solve(x,y,1,r)
        assert solve(x,y,1,r+F(1,10**20))
    values = [last,high,low,tie,F(1,2)]
    for x,y,r,m in product(values,values,ALL,(1,3)):
        for a,b in [([x],[y]),([x,y],[y,x]),([x,tie],[y,last])]:
            assert exhaustive(a,b,m,r)==solve(a,b,m,r)


def main():
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    prior = {}
    print('lamps instance matches at 1 1.005 1.01 1.02 21/19')
    for n in (4,5):
        matches = {r:set() for r in ALL}
        certified = {r:set() for r in RATIOS}
        for i,panel in enumerate(data):
            a,b = [[tuple(map(F,row[:,:n].ravel().tolist())) for row in family]
                   for family in panel]
            for j,k in product(range(6),repeat=2):
                x,y = a[j],b[k]
                bound = max(certificate(u,v) for u,v in zip(x,y))
                for r in ALL:
                    if solve(x,y,255,r):
                        matches[r].add((i,j,k))
                    if r in RATIOS and bound>=r:
                        certified[r].add((i,j,k))
                assert ((i,j,k) in matches[ALL[0]])==(shared(x,y,255) is not None)
            counts = [sum(key[0]==i for key in matches[r]) for r in ALL]
            if i==0:
                assert counts[-1]==(36 if n==4 else 14)
            print(n,i,*counts)
        print('lamps ratio matches separated_instances extra_excluded')
        for u,v in zip(ALL,ALL[1:]):
            assert matches[u]<=matches[v]
        for r in ALL:
            group = matches[r]
            if n==5:
                assert group<=prior[r]
            extra = '-'
            if r in RATIOS:
                assert group.isdisjoint(certified[r])
                extra = 576-len(group)-len(certified[r])
            print(n,r,len(group),16-len({i for i,j,k in group}),extra)
        prior = matches


if __name__=='__main__':
    controls()
    main()
