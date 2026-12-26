import numpy as np
from effective_trace_audit import lookup,scan
from effective_trace_score import check_table,separate,fields

table = lookup()
check_table(table)
bad = table.copy()
bad[11*256+1] = 0
try:
    check_table(bad)
except AssertionError:
    pass
else:
    raise AssertionError('False zero plateau accepted')

def toy(t):
    return np.stack([255-t,np.ones_like(t)],axis=-1)[:,None,:]

flags,reached,start,end = scan(np.arange(256),table,toy)
assert len(reached)==256 and len(flags)==255 and sum(flags)==230
assert flags[127] and not flags[0] and not flags[-1]
assert start.tolist()==[[255,1]] and end.tolist()==[[0,1]]
n = np.zeros((3,16,3))
r = np.zeros((3,16))
n[1,0] = [3,4,0]
r[2,1] = 6
assert separate(n,r,[0,1,2]).tolist()==[5,6,6]
r[2,1] = 1e-10
try:
    separate(n,r,[0,1,2])
except ValueError:
    pass
else:
    raise AssertionError('Ambiguous distance accepted')
k,checks = fields({(0,0),(9,50),(220,0),(241,90),(254,90)})
assert k==2 and all(m>0 and c==0 for m,c in checks)
print('Independent table, batched toy scan, ambiguity and plateau controls passed')
