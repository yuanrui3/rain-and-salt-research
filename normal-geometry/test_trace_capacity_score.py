from fractions import Fraction as Q
from trace_capacity_score import partition
from trace_capacity import cuts

def exact(x):
    return Q(x),Q(x)
times = (0,10,20,30)
values = ((0,10,Q(21,2)),(10,20))
brackets = [[exact(x) for x in row] for row in values]
groups = partition(exact(10),brackets,times)
assert [(a,sorted((k,c) for k,c,j in events)) for a,b,events in groups]==cuts(10,times,values)
for bad in ([[(9,11)]],[[(4,6),(5,7)]]):
    try:
        partition(exact(10),bad,times)
    except ArithmeticError:
        continue
    raise AssertionError('Unresolved cuts accepted')
print('Exact tied groups and rejection of ambiguous order and clipping passed')

# Exercise batch overlap and independent channel-count checks on a staircase.
import numpy as np
from unittest.mock import patch
from trace_capacity_audit import audit

def staircase(t):
    rows = np.zeros((len(t),721,2),dtype=np.int16)
    rows[:,:260,0] = np.arange(1,261)[None,:]>=t[:,None]
    rows[:,0,1] = t<=129
    return rows

# Replace the independently computed domain endpoint too for this invented case.
toy = [(i+1,i+1,[(i,0,0)]) for i in range(260)]
toy[128][2].append((0,1,0))
with patch('trace_capacity_audit.packed',staircase),patch('trace_capacity_audit.np.log1p',return_value=300*((11+.57)*3.6/(4186*.025))/3600):
    audit((300,300),toy,[260,1])
    for bad,counts in [(toy,[259,1]),(toy[:128]+toy[129:],[259,0])]:
        try:
            audit((300,300),bad,counts)
        except AssertionError:
            continue
        raise AssertionError('Corrupted staircase accepted')
print('Invented audit batches, simultaneous transitions and corruptions passed')
