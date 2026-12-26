"""A reference sweep on irregular rational bins with repeated transitions."""
from fractions import Fraction as Q
from itertools import combinations
from midpoint import losses
from intervals import classify,histogram

for edges in ([Q(1,3)],[Q(1,4),Q(1,2),Q(3,4)],[Q(3,10),Q(7,10)]):
    bins = [Q(0),*edges,Q(1)]
    for cuts in combinations([Q(i,20) for i in range(1,20) if Q(i,20) not in edges],3):
        layout = sorted(bins+list(cuts))
        values = []
        for a,b in zip(layout,layout[1:]):
            i,j = classify((a+b)/2,cuts,edges)
            mid = (bins[j]+bins[j+1])/2
            values.append(int(i!=classify(mid,cuts,edges)[0]))
        sweep = histogram(values,layout).get(1,0)
        estimate = sum(losses(l,r,[[x for x in cuts if l<x<r]])[0]
                       for l,r in zip(bins,bins[1:]))
        assert sweep==estimate
print('Independent rational interval sweep matched midpoint lengths')
