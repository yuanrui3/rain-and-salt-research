"""Exercise the report on hand-calculated trajectories only."""
from fractions import Fraction as Q
from order_score import compare,describe


def synthetic(cells,points,s):
    cuts = [(Q(20*r+i+1,200),)*2 for i,r in enumerate(cells)]
    steps = [[(0,i,i+1)] for i,r in enumerate(cells)]
    histories = [[(i,i) for i in range(len(cells)+1)]]
    return compare({2:(cuts,steps,None,histories)},points,10,s)


rows,n = synthetic([1,3],(3,),2)
assert [r.records for r in rows]==[2,2,None] and n==3
assert rows[2].conflict==(1,(2,0))
assert 'infeasible' in describe(rows,n,2)
rows,n = synthetic([2,5],(5,),1)
assert [r.records for r in rows]==[2,2,4] and n==3
assert rows[2].baseline==(3,1,(0,(2,0),1,2))
assert '| paired | 4 | 12 | no | 3 | 1 |' in describe(rows,n,3)
assert '| paired | 4 | 12 | yes | 3 | 1 |' in describe(rows,n,4)
rows,n = synthetic([4,5],(5,),2)
assert [r.records for r in rows]==[2,3,4] and n==3
assert rows[1].baseline==(2,1,(0,(2,0,1),2,3))
rows,n = synthetic([0],(),5)
assert [r.records for r in rows]==[1,1,1] and n==1
try:
    synthetic([4,5],(4,),2)
except AssertionError:
    pass
else:
    raise AssertionError('Wrong baseline accepted')
print('PASS rank collision, separate failure, paired failure, budget, removed pulse and baseline rejection')

# On the original grid two changes occupy the first saved interval after a
# one-cell pulse. Replacing the single split suffices for the separate test.
from choices import events,minimum
base = [(1,2,0),(3,2,0)]
assert minimum(events(base,4,1,'original')).points==(3,)
assert minimum(events(base,4,1,'separate')).points==(2,)
assert minimum(events(base,4,1,'paired')).points==(1,2,3)
rows,upper = synthetic([1,3],(3,),1)
assert [r.records for r in rows]==[2,2,4] and upper==3
assert rows[1].baseline==(2,1,(0,(2,0,1),0,2))
print('PASS same record count, invalid old boundary and different paired minimum')
