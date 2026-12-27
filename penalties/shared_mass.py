"""One common transfer for the five fixed channels."""
from fractions import Fraction as F
from itertools import permutations
import pair_mass as m

# In this orientation all original gaps are positive.
SIGNS = (-1,1,1,1,1)


def interval(start, gain, cap):
    if min(gain[3:])<=0:
        return None
    low = max(start[j]/gain[j] for j in (3,4))
    limit = min((start[j]/gain[j] for j in range(3) if gain[j]>0),default=None)
    if low>cap or (limit is not None and low>=limit):
        return None
    return low, min(limit,cap) if limit is not None else cap, limit is None or limit>cap


def probe(start,gain,cap,result):
    def gaps(x):
        return [a-x*b for a,b in zip(start,gain,strict=True)]
    ends = sorted({0,cap,*[a/b for a,b in zip(start,gain,strict=True) if b and 0<a/b<cap]})
    for x in ends+[(a+b)/2 for a,b in zip(ends,ends[1:])]:
        y = gaps(x)
        keep = min(y[:3])>0
        ok = keep and max(y[3:])<=0
        if result is None:
            assert not ok
        else:
            lo,hi,closed = result
            assert ok == (lo<=x and (x<hi or (x==hi and closed)))
            assert (keep and max(y[3:])<0)==(ok and x>lo)


def report():
    labels,scores,images = m.influence.predictions()
    data = m.influence.collect(scores,images)
    labels = tuple(map(int,labels))
    unit = F(1,len(labels))
    fields = [[tuple(F(float(v)) for v in data[arm,k]) for arm in ('main','both')]
              for k in m.folds.CHANNELS]
    d = [[s*(y-x) for x,y in zip(a,b,strict=True)] for s,(a,b) in zip(SIGNS,fields,strict=True)]
    start = [sum(row)*unit for row in d]
    assert min(start)>0
    lower = max(m.check(row,labels,m.solve(row,labels)) for row in d[3:])
    count = 0
    feasible = []
    for block in m.groups(labels):
        for i,j in permutations(block,2):
            count += 1
            gain = [row[i]-row[j] for row in d]
            result = interval(start,gain,unit)
            probe(start,gain,unit,result)
            if result is not None:
                lo,hi,_ = result
                feasible.append((lo,-hi,i,j))
    print('total weak strict',count,len(feasible),sum(x<-y for x,y,_,_ in feasible))
    if not feasible:
        print('unavailable')
        return
    lo,negative,i,j = min(feasible)
    assert lo>=lower
    print('minimum',format(float(lo),'.10f'),'attains bound',lo==lower)
    for t in sorted({lo,(lo-negative)/2}):
        q = [unit]*len(labels)
        q[i] -= t
        q[j] += t
        assert min(q)>=0 and max(q)<=2*unit
        assert all(sum(q[r] for r in block)==len(block)*unit for block in m.groups(labels))
        diff = [m.folds.dot(q,b)-m.folds.dot(q,a) for a,b in fields]
        assert diff[0]<0 and min(diff[1:3])>0 and max(diff[3:])<=0
        assert (max(diff[3:])==0)==(t==lo)
        print(format(float(t),'.10f'),*(m.folds.direction(x) for x in diff))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
