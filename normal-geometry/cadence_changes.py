"""Timestamp sets for each cut, from threshold events and direct samples."""
import numpy as np
from effective_trace import symbol
from effective_trace_audit import lookup


def changes(initial,groups):
    live = [list(map(int,row)) for row in initial]
    raw,canonical = [],[]
    for _,_,events in groups:
        before = {k:symbol(*live[k]) for k,_,_ in events}
        for k,c,j in events:
            assert live[k][c]==j+1
            live[k][c] = j
        raw.append(set(before))
        canonical.append({k for k,s in before.items() if s!=symbol(*live[k])})
    return raw,canonical


def direct(reps,packer,batch=128):
    table = lookup()
    raw,canonical = [],[]
    for i in range(0,len(reps)-1,batch):
        values = packer(reps[i:i+batch+1]).astype(np.int32)
        ids = values[...,0]*256+values[...,1]
        for x,target in ((ids,raw),(table[ids],canonical)):
            assert np.all(x[1:]<=x[:-1])
            target.extend(set(np.flatnonzero(row).tolist()) for row in x[1:]!=x[:-1])
    return raw,canonical
