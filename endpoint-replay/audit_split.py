"""Check sufficiency by runs and the lower bound by disjoint requirements."""
from bisect import bisect_right


def audit(steps,ranks,m,points,proof):
    if points is None:
        witnesses = [proof]
    else:
        assert len(points)==len(proof) and all(0<x<m for x in points)
        assert points==sorted(set(points))
        observed = set()
        for step,q in zip(steps,ranks,strict=True):
            segment = bisect_right(points,q)
            for key in step:
                assert (segment,key) not in observed
                observed.add((segment,key))
        witnesses = proof
    previous = 0
    for l,h,j,i,key in witnesses:
        assert 0<=j<i<len(steps) and key in steps[j] and key in steps[i]
        assert (l,h)==(ranks[j]+1,ranks[i])
        if points is None:
            assert l>h
        else:
            assert previous<l<=h
            previous = h
