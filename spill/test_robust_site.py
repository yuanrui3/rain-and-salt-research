"""Artificial direct paths and triangle graphs. No bank study records."""
from fractions import Fraction as F
from itertools import product

from robust_site import bounds, candidates, contrast


def direct(levels,first,p,c):
    x = y = F(0)
    for i,z in enumerate(levels):
        x = F(1) if z>=p else x/2
        y = F(1) if z>=(c if i<first else p) else y/2
    return x-y


def check():
    # Identical all-low and all-high readings. Only the second example
    # makes both thresholds depend on the very same passage sign.
    split = (((1,2),(2,2)),((1,3),(2,3)))
    linked = (((1,2),(1,2)),((2,3),(2,3)))
    assert bounds(split,[2,1,0],2)==(0,F(1,2))
    assert bounds(linked,[2,1,0],2)==(F(1,4),F(1,4))
    # Destination height one and a crest lowered from two to zero.
    # Coupling the destination and crest signs removes the mixed pair.
    def single_edge(dest,gate):
        return 1+dest,2+gate
    all_pairs = {single_edge(a,b) for a,b in product((0,1),repeat=2)}
    same_sign = {single_edge(a,a) for a in (0,1)}
    assert all_pairs==candidates(split) and same_sign==candidates(linked)
    assert min(direct([2,1,0],2,*p) for p in same_sign)==F(1,4)
    assert min(direct([2,1,0],2,*p) for p in all_pairs)==0
    same = (((2,2),(2,3)),((2,2),(3,3)))
    assert bounds(same,[2,0],1)==(0,None)

    # Triangle source S, via V, destination D. Direct SD is fixed,
    # SV is edited and VD is fixed. Independent sign per vertex and edge.
    count = 0
    shapes = set()
    for nominal in product((0,1,2),repeat=5):
        for old,new in ((2,1),(3,1),(3,2)):
            def paths(gate,offsets):
                s,v,d,sd,vd = [h+b for h,b in zip(nominal,offsets,strict=True)]
                def minimum(crest):
                    return min(max(s,sd,d),max(s,crest+gate,v,vd,d))
                return minimum(new),minimum(old)
            exact = {paths(g,signs) for g in (0,1) for signs in product((0,1),repeat=5)}
            readings = tuple(tuple(paths(g,[bit]*5) for bit in (0,1)) for g in (0,1))
            result = candidates(readings)
            if result is None:
                assert any(p==c for p,c in exact)
            else:
                assert result==exact
            count += 1
            shapes.add((readings,tuple(sorted(exact))))
    checks = 0
    for readings,exact in shapes:
        for levels in product(range(5),repeat=3):
            for first in range(4):
                vals = [direct(levels,first,p,c) for p,c in exact]
                assert vals==[contrast(levels,first,p,c) for p,c in exact]
                lo,hi = bounds(readings,levels,first)
                assert lo==min(vals) and (hi is None or hi==max(vals))
                checks += 1
    print(count,'triangle configurations and',checks,'interval checks passed')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
