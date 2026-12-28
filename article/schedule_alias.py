"""Shared timing decisions on equivalence classes of predicted frost bytes."""
from collections import defaultdict
from fractions import Fraction as F
import numpy as np
from schedule_oracle import errors,HERE,FITS,sha256,replay

PLAN = 'cd38ef2aa74d4eca8c3aac33cae79d844a3301fa78e2308d98024faacf862484'
NAMES = ('sign','sums','absolute','signed','bytes','identity')
RULES = ('smaller','larger','early','late')


def keys(delta,base):
    totals = abs(delta).reshape(len(delta),2,2).sum(axis=2)
    return [np.sign(totals[:,1:]-totals[:,:1]),totals,abs(delta),delta,
            np.column_stack((delta,base)),np.arange(len(delta))[:,None]]


def cases():
    record = replay.record()
    replay.check(record,replay.fixture())
    data = {name:(q,ref,fine) for name,q,ref,fine in record[2]}
    def frost(arm):
        return replay.SURFACE.packed(data[arm][0])[...,2].astype(int)
    base = frost('coarse')
    b = errors(*data['coarse'])
    for arm in FITS:
        a = errors(*data[arm])
        scale = max(float(v).as_integer_ratio()[1] for x in [a,b] for v in x.flat)
        raw = [(int(float(u)*scale)-int(float(v)*scale)) for u,v in zip(a.flat,b.flat)]
        gaps = np.array(raw,dtype=object).reshape(a.shape).transpose(1,2,0)
        yield arm,frost(arm)-base,base,gaps,scale


def search(costs,limit):
    # All points on a frontier have different roughness and normal sums.
    frontier = [(0,0,0)]
    for i,(early,late) in enumerate(costs):
        candidates = sorted((a+x,b+y,mask|(j<<i)) for a,b,mask in frontier
                            for j,(x,y) in enumerate([early,late]))
        frontier = []
        for v in candidates:
            if not frontier or frontier[-1][1]>v[1]:
                frontier.append(v)
        if len(frontier)>100000:
            return 'unknown',None
    for a,b,mask in frontier:
        if max(a,b)<limit:
            return 'frontier',[int(mask>>j&1) for j in range(len(costs))]
    return 'empty',None


def classify(key,gaps,scale):
    groups = defaultdict(list)
    for i,row in enumerate(key):
        groups[tuple(row)].append(i)
    entries = list(groups.values())
    costs = np.array([gaps[ids].sum(axis=0) for ids in entries],dtype=object)
    unit = scale*len(key)
    limit = -F(unit,10**9)
    minima = costs.min(axis=1).sum(axis=0)
    excess = minima-gaps.min(axis=1).sum(axis=0)
    v = gaps[:,1]-gaps[:,0]
    conflicts = sum((v[ids].min(axis=0)<0)&(v[ids].max(axis=0)>0) for ids in entries)
    assert np.array_equal(excess>0,conflicts>0)
    policy = None
    if max(minima)>=limit:
        status = 'bound'
    else:
        for j,status in enumerate(['rough','normal']):
            bits = (costs[:,1,j]<costs[:,0,j]).astype(int)
            if max(costs[np.arange(len(entries)),bits].sum(axis=0))<limit:
                policy = bits
                break
        if policy is None:
            status,policy = search(costs,limit)
    ids = [] if policy is None else sorted(i for g,t in zip(entries,policy,strict=True) if t for i in g)
    return [len(entries),sum(len(g)==1 for g in entries),*conflicts,
            *(f'{n/unit:.14e}' for n in [*minima,*excess]),status,
            ','.join(map(str,ids)) or '-']


def main():
    assert __debug__ and sha256((HERE/'ScheduleAliasPlan.md').read_bytes()).hexdigest()==PLAN
    print('arm rule ties late differs ice rough normal win')
    rows = []
    for arm,d,b,v,scale in cases():
        labels = keys(d,b)
        sign = labels[0][:,0]
        branch = abs(d[:,2:])<abs(d[:,:2])
        for rule,late in zip(RULES,[sign<0,sign>0,np.zeros_like(sign,bool),np.ones_like(sign,bool)],strict=True):
            raw = v[np.arange(len(v)),late.astype(int)].sum(axis=0)
            den = len(v)*scale
            print(arm,rule,sum(sign==0),sum(late),sum((branch!=late[:,None]).any(axis=1)),
                  *(f'{n/den:.14e}' for n in raw[[0,2,3]]),int(max(raw[2:])*10**9 < -den))
        for label,key in zip(NAMES,labels,strict=True):
            rows.append([arm,label,*classify(key,v[:,:,2:],scale)])
    print('arm key groups unique opposed_r opposed_n min_r min_n excess_r excess_n status late')
    for row in rows:
        print(*row)


if __name__=='__main__':
    main()
