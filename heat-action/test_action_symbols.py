"""Connect invented byte histories to the pulse code without running a forecast."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import pairwise
from order_score import compare,describe
from reverse_choices import check_report
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'return-risk'))
import risk_evaluation
from measure import changed
from effective_trace import symbol

# Five times on an invented 31-cell grid. The low-coverage and zero-frost
# branches deliberately conceal changes. Two updates share a raw cut.
initial = [(242,2),(12,0),(11,2),(17,2),(24,1)]
raw = [(0,[(0,0,241)]),(2,[(0,0,240)]),(3,[(1,0,11)]),
       (4,[(2,0,10)]),(5,[(3,1,1)]),(7,[(0,0,239),(4,1,0)]),
       (9,[(2,1,1)]),(10,[(0,0,238)]),(16,[(3,1,0)]),
       (30,[(0,1,1)])]
m,s = 31,5
locations = [Q(100*r+i+1,100*m) for i,(r,step) in enumerate(raw)]
events = [(0,0,step) for r,step in raw]
branch = changed(initial,events,[(q,q) for q in locations],symbol)
assert len(branch[0])==6 and sum(map(len,branch[1]))==7
try:
    compare({2:branch},(10,16,30),m,s)
except AssertionError:
    pass
else:
    raise AssertionError('Redundant baseline split accepted')
points = (10,30)  # The split at 10 also separates the changes in 5 and 16.
summary,upper = compare({2:branch},points,m,s)
check_report(describe(summary,upper,20),{2:branch},points,m,s,20)


def direct(x):
    # Replay the actual raw byte decrements, then implement the symbol rule
    # separately. No translated ranks or canonical event list used here.
    state = [list(v) for v in initial]
    for threshold,(_,step) in zip(locations,raw):
        if threshold>=x:
            break
        for k,c,j in step:
            state[k][c] -= 1
    return tuple((min(240,j),f) if f and j>10 else (0,0) for j,f in state)


samples = [(direct(Q(i,m)),direct(min(Q(1),Q(i+s,m)))) for i in range(m+1)]
assert samples[-1][1]==samples[-1][0]
assert samples[0][0][2]!=(0,0) and samples[0][1][2]==(0,0)
assert samples[0][1][3]==(17,2) and samples[1][1][3]==(17,1)
for row in summary:
    bad = []
    worst = 0
    for idx,(left,right) in enumerate(pairwise((0,*points,m))):
        for time in range(5):
            for arm in ((0,1) if row.label=='separate' else (0,)):
                def read(v):
                    if row.label=='paired':
                        return (v[0][time],v[1][time])
                    return v[arm][time]
                ranks = [j for j in range(left,right) if read(samples[j])!=read(samples[j+1])]
                worst = max(worst,len(ranks))
                if len(ranks)>1:
                    key = (2,time,arm) if row.label=='separate' else (2,time)
                    bad.append((idx,key,*ranks[:2]))
    assert row.baseline==(worst,len(bad),min(bad,default=None))
print('PASS raw byte collapses, joint changes, first and last shifted cells, direct baseline counts')
