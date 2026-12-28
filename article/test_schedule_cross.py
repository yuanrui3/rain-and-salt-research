"""Verify the actual separating inequalities without searching for weights."""
from fractions import Fraction as Q
from itertools import combinations
from schedule_oracle import replay,errors,FITS,HERE,sha256
from schedule_cross import PLAN,best

assert __debug__ and sha256((HERE/'ScheduleCrossFitPlan.md').read_bytes()).hexdigest()==PLAN
assert best([(0,2)],[(1,0)])==(Q(2,3),Q(1,3))
assert best([(0,0)],[(1,0)])==(0,0)
assert best([(2,4)],[(0,1)])==(2,1)
raw={k:errors(a,b,c) for k,a,b,c in replay.record()[2] if k in (*FITS[:4],'coarse')}
def cost(key,i,j):
    arm,field=key.split('_')
    index=({'r':2,'n':3}[field],i,j)
    return Q(float(raw[arm][index]))-Q(float(raw['coarse'][index]))

rows=(HERE/'schedule-cross.txt').read_text().splitlines()[1:]
expected=[*combinations(FITS[:4],2),FITS[:4]]
excluded=[]
for row,group in zip(rows,expected,strict=True):
    g,a,b,w,value,status,ids=row.split()
    assert tuple(g.split(','))==group and ids=='-'
    assert a[:-2] in group and b[:-2] in group and a[:-2]!=b[:-2]
    t=Q(w)
    assert 0<=t<=1
    total=Q()
    for i in range(164):
        total+=min(t*cost(a,i,j)+(1-t)*cost(b,i,j) for j in range(2))
    assert f'{float(total/164):.14e}'==value
    if total>=Q(-164,10**9):
        assert status=='excluded'
        excluded.append(group)
    else:
        assert status=='open'
assert excluded==[('endpoint','history'),('endpoint','both'),FITS[:4]]
