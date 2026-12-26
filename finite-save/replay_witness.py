"""Re-evaluate every maximizing witness independently of the segment walk."""
from fractions import Fraction as Q
import numpy as np


def recover(records,code,x):
    # The previous and current upper endpoints suffice for any ordered table.
    if not 0<=code<len(records):
        raise ValueError('Bad code')
    if code and records[code-1][0][1]>=x:
        raise ArithmeticError('An earlier endpoint may select this heat')
    (lo,hi),(a,b) = records[code]
    if lo<x:
        raise ArithmeticError('Input may be past selected endpoint')
    return (a+b)/2


def check(tables,results,replay,canonical):
    assert tables.keys()==results.keys()
    for name,branches in results.items():
        for m,branch in enumerate(branches,2):
            (count,index,code,x),zero = branch[:2]
            records = tables[name]
            restored = recover(records,code,x)
            zero_restored = recover(records,0,Q(0))
            raw = replay(m,[x,restored,Q(0),zero_restored])
            traces = np.array([[canonical(int(j),int(f)) for j,f in row] for row in raw])
            distances = np.count_nonzero(np.any(traces[::2]!=traces[1::2],axis=-1),axis=1)
            assert distances.tolist()[0]==count
            assert (distances.tolist()[1]>2)==zero
