"""Invented trajectories with a hidden cut and duplicated zero endpoints."""
from fractions import Fraction as Q
import numpy as np
from layout import ZERO,ONE,point
from measure import changed,counts,measure

def group(j,f):
    return (min(240,j),f) if j>10 and f else (0,0)


initial = [(40,1)]*3+[(241,3)]
raw = [(0,0,[(3,0,240)]),(0,0,[(0,1,0),(1,1,0)]),(0,0,[(2,1,0)])]
edges = [point(Q(i,4)) for i in [1,2,3]]
cuts,steps,seen,rows = changed(initial,raw,edges,group)
assert cuts==edges[1:] and seen=={(40,1),(40,0),(241,3),(240,3)}
n = np.tile([0.,0.,1.],(16,1))
r = np.zeros(16)
f = {(40,1):(n,r),(0,0):(-n,r+.5)}
tables = [[(ZERO,ONE),(ZERO,ZERO),(ONE,ONE)],[(ZERO,ZERO),(ZERO,ONE),(ONE,ZERO)]]
assert counts(tables[0])==(1,1)
a,b = measure(cuts,steps,rows,tables,[f,f])
assert a[0]==(3,0,0,Q(0)) and a[1] and a[3]==(Q(1,2),)*2
assert b[0]==(3,3,2,Q(4,5)) and not b[1] and b[3]==(Q(1,4),)*2
assert a[-1]==b[-1]==(2.,.5)
# Only zero fails in this example.
other = [(ZERO,ONE),(edges[1],ZERO),(ONE,ONE)]
only, = measure(cuts,steps,rows,[other],[f,f])
assert only[1] and not only[2] and only[3]==(0,0)
print('PASS hidden cuts, simultaneous timestamps, shared edges and point failure')
