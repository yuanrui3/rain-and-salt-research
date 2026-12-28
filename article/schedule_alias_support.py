"""Shared fallback for keys absent from all other original folds."""
from collections import defaultdict
from schedule_alias import HERE,sha256,replay,cases,classify,keys,NAMES,np

PLAN = '8f529e204bbb04597e3d76371dec0dcf3f54227b1de27e0d1a9b1912aa94cdd3'


def folds():
    _,events = replay.fixture()
    counts = defaultdict(int)
    result = []
    for e in events[::2]:
        tag = int(e[3,2]),bool(e[1,3]<0)
        result.append(counts[tag]%4)
        counts[tag] += 1
    assert len(counts)==10 and list(np.bincount(result))==[45,42,39,38]
    return np.array(result)


def support(key,f,active):
    groups = defaultdict(list)
    for i,values in enumerate(key):
        groups[tuple(values)].append(i)
    merged = np.zeros((2,len(key),1),int)
    counts = np.zeros(3,int)
    for number,ids in enumerate(groups.values(),1):
        selected = [i for i in ids if active[i]]
        n = len(selected)
        any_fold = len(set(f[ids]))>=2
        other = len(set(f[selected]))>=2
        counts += n*np.array([len(ids)>1,n>1,other])
        if any_fold:
            merged[0,ids,0] = number
        if other:
            merged[1,ids,0] = number
    return counts,merged


def main():
    assert __debug__ and sha256((HERE/'ScheduleAliasSupportPlan.md').read_bytes()).hexdigest()==PLAN
    print('fit key rule active repeat repeat_active cross_active fallback groups unique',
          'opposed_r opposed_n min_r min_n excess_r excess_n status late')
    f = folds()
    for arm,d,b,v,scale in cases():
        active = (v[:,0,2:]!=v[:,1,2:]).any(axis=1)
        for name,k in zip(NAMES,keys(d,b),strict=True):
            counts,labels = support(k,f,active)
            for tag,index in zip(['any','active'],labels):
                print(arm,name,tag,active.sum(),*counts,(index==0).sum(),*classify(index,v[:,:,2:],scale))


if __name__=='__main__':
    main()
