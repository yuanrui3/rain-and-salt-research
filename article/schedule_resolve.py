from math import gcd
from schedule_reversal import HERE,cases,np,sha256,F,combinations

PLAN='b4ea3087362bf646c514ce55c19b5e851a53018cca4a8b4d7880266af55e955e'

def choices(n,k=6):
    if k==1:
        yield (n,)
    else:
        for i in range(n+1):
            for row in choices(n-i,k-1):
                yield (i,)+row

def csv(v):
    return ','.join(map(str,v)) or '-'

def solve(x,unit,omit):
    n=len(x)-1
    seen=set()
    keep=np.arange(n+1)!=omit
    ids=np.flatnonzero(keep)
    z=x[keep]
    active=np.flatnonzero((z[:,0]!=z[:,1]).any(axis=1))
    def fmt(t,m=1):
        return f'{float(F(t,n*unit*m)):.12e}'
    for size in range(2,17):
        pending={}
        for w in choices(size):
            if gcd(*w)!=1:
                continue
            v=z @ np.array(w,dtype=object)
            lower=v.min(axis=1).sum()
            if lower*10**9>=-size*n*unit:
                return ['excluded',len(seen),csv(w),'-','-',fmt(lower,size)]
            if len(seen)+len(pending)<256:
                bits=tuple(map(int,v[:,1]<v[:,0]))
                if bits not in seen:
                    pending.setdefault(bits,w)
        for key,w in pending.items():
            seen.add(key)
            b=np.array(key)
            init=z[np.arange(n),b]
            total=init.sum(axis=0)
            delta=z[np.arange(n),1-b]-init
            for k in range(3):
                for flips in combinations(active,k):
                    result=total
                    for j in flips:
                        result=result+delta[j]
                    if max(result)*10**9 < -n*unit:
                        for j in flips:
                            b[j]^=1
                        return ['win',len(seen),csv(w),csv(ids[list(flips)]),csv(ids[b==1]),*map(fmt,result)]
    return ['open',len(seen)]

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleResolvePlan.md').read_bytes()).hexdigest()==PLAN
    rows=list(cases())[1:4]
    unit=max(r[-1] for r in rows)
    x=np.concatenate([v[:,:,2:]*(unit//s) for name,_,_,v,s in rows],axis=2)
    print('omit status tested weights flips late gaps_or_bound',flush=True)
    for line in (HERE/'schedule-reversal.txt').read_text().splitlines():
        if line.endswith(' open'):
            omit=int(line.split()[0][4:])
            print(omit,*solve(x,unit,omit),flush=True)
