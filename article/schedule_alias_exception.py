"""Minimum pair-specific overrides of a constant schedule."""
from schedule_alias import HERE,sha256,cases,keys,np

PLAN = '5a92804bd56471cdf0171206b6b331988f92988c175575a96610558681d4c1d3'


def solve(x,scale,t):
    n = len(x)
    initial = x[:,t].sum(axis=0)
    moves = x[:,1-t]-x[:,t]
    active = [i for i,(a,b) in enumerate(moves) if a or b]
    def won(value):
        return value*10**9 < -n*scale
    def result(ids,method):
        a,b = initial+moves[list(ids)].sum(axis=0)
        assert won(max(a,b))
        return [*bounds,len(ids),method,','.join(map(str,sorted(ids))) or '-',
                f'{a/(n*scale):.14e}',f'{b/(n*scale):.14e}']
    bounds,orders = [],[]
    for j,start in enumerate(initial):
        order = sorted(active,key=lambda i:(moves[i,j],i))
        orders.append(order)
        count = 0
        while not won(start) and count<len(order) and moves[order[count],j]<0:
            start += moves[order[count],j]
            count += 1
        bounds.append(count if won(start) else '-')
    if '-' in bounds:
        return [*bounds,'-','bound','-','-','-']
    k = max(bounds)
    for j,order in enumerate(orders):
        ids = order[:k]
        if won(max(initial+moves[ids].sum(axis=0))):
            return result(ids,['rough','normal'][j])
    states = [[(*initial,())]]
    for i in active:
        states.append([])
        for size in range(len(states)-1,0,-1):
            options = states[size]+[(a+moves[i,0],b+moves[i,1],p+(i,)) for a,b,p in states[size-1]]
            keep = []
            for a,b,p in sorted(options):
                if not keep or b<keep[-1][1]:
                    keep.append((a,b,p))
            states[size] = keep
        if sum(map(len,states))>100000:
            return [*bounds,'-','unknown','-','-','-']
    for group in states:
        for a,b,p in group:
            if won(max(a,b)):
                return result(p,'search')
    return [*bounds,'-','empty','-','-','-']


if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleAliasExceptionPlan.md').read_bytes()).hexdigest()==PLAN
    print('arm default rough_lb normal_lb minimum method ids rough normal')
    for name,d,b,v,scale in cases():
        full = keys(d,b)[4]
        x = v[:,:,2:]
        for i in np.flatnonzero((x[:,0]!=x[:,1]).any(axis=1)):
            assert np.sum((full==full[i]).all(axis=1))==1
        for t in (0,1):
            print(name,t,*solve(x,scale,t))
