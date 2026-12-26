"""Additional check on a decoded table with zero aligned reference cuts."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np
from storage_check import serialize,read

sys.path.append(str(Path(__file__).resolve().parents[1]/'forecast-branch'))
from enclose import smooth
from audit_branch import pack
from effective_trace_audit import lookup


def verify_table(table,p,r):
    ends,reps = read(serialize(table,p),p)
    m = 2**p-1
    lookup_table = lookup()
    previous = [0]+ends[:-1]
    largest = 0
    for air in (2,3,4):
        values = Q(1943+1100*air,8500),Q(41652,104650),Q(4,5)*smooth(Q(air,3))
        for i in range(0,len(ends),40):
            words = [q for row in zip(previous[i:i+40],ends[i:i+40],reps[i:i+40],strict=True) for q in row]
            pairs,_ = pack(values,range(0,7201,10),[Q(q,m) for q in words])
            labels = lookup_table[pairs[...,0]*256+pairs[...,1]].reshape(-1,3,721)
            distances = np.count_nonzero(labels[:,:2]!=labels[:,2:3],axis=2)
            largest = max(largest,int(distances.max()))
            assert largest<=r
    return largest
