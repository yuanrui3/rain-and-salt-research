"""Enumerate entire small histories and all records without the segment merger."""
from itertools import combinations,product
from fractions import Fraction as Q
from math import dist
import numpy as np
from shade_analysis import compare
from differences import history
from sweep_check import changed_segments
from layout import point
from witness_check import lower_witness,upper_witness

labels = [(x,1) for x in (4,3,2,1)]
cuts = [point(Q(x,14)) for x in range(1,12,2)]
# Every cut is between two integer grid points. Both observation orders vary.
samples = [Q(j,28) for j in range(29)]
trials = 0
for changes in combinations(range(6),3):
    events = [int(i not in changes) for i in range(6)]
    steps = []
    groups = []
    counts = [0,0]
    for k in events:
        a = counts[k]
        steps.append([(k,labels[a],labels[a+1])])
        groups.append((0,0,[(k,0,labels[a+1][0])]))
        counts[k] += 1
    rows = history([labels[0]]*2,steps)
    def read(h,k):
        j = sum(h>x and obs==k for (x,_),obs in zip(cuts,events,strict=True))
        return labels[j]
    for split in (1,3,6):
        table = [(point(Q(split,7)),point(Q(0))),(point(Q(1)),point(Q(1)))]
        spans = list(changed_segments(cuts,steps,rows,table))
        for variant in range(3):
            field = {z:np.array([[(i*i+variant*i)%9/8],[(7*i+variant)%9/8]])
                     for i,z in enumerate(labels)}
            def d(a,b):
                return max(dist(x,y) for x,y in zip(field[a],field[b],strict=True))
            half,lower,upper,decision = compare(steps,rows,spans,[set(labels)]*2,[field,field])
            predicted = [(read(h,k),read(Q(int(h>Q(split,7))),k))
                         for h,k in product(samples,range(2))]
            assert max(d(a,b) for a,b in predicted)==upper[0]
            pairs = list(zip(labels,labels[1:]))
            assert max(d(a,b)/2 for a,b in pairs)==half[0]
            assert max(min(max(d(a,z),d(b,z)) for z in labels) for a,b in pairs)==lower[0]
            for rec in (half,lower):
                lower_witness(rec,cuts,cuts,groups,read,field,rec is half)
            upper_witness(upper,cuts,table,read,field)
            trials += 1
assert trials==180
print('PASS 180 complete history checks with independent heat samples and witness replay')
