"""Capped cross-checks on the endpoint correction."""
from schedule_fault_edge import CAP,records,HERE,sha256

PLAN = 'dde4df1b84f191601329323b9011923d15619897e12689c2e9f88ba3fe4aead7'


def canonical(costs):
    n = len(costs[0])
    m = max(x.denominator for row in costs for pair in row for x in pair)
    active = [i for i in range(n) if any(d[i][0]!=d[i][1] for d in costs)]
    rows = [[tuple(int(v*m) for v in pair) for pair in d] for d in costs]
    return rows,n,m,active


def reserve(costs,cap=CAP):
    (r,t),n,m,ids = canonical(costs)
    sorted_ids = sorted(ids,key=lambda i:(-abs(t[i][0]-t[i][1]),i))
    reserved,*other = sorted_ids
    default = [int(y<x) for x,y in t]
    limit = -n*m
    base = sum(map(min,t))+abs(t[reserved][0]-t[reserved][1])
    count = visited = 0
    first = None
    def search(j,value):
        nonlocal count,visited,first
        if visited>=cap:
            raise OverflowError('reserved search cap')
        visited += 1
        if value*10**9>=limit:
            return
        if j<len(other):
            i = other[j]
            search(j+1,value)
            default[i] ^= 1
            search(j+1,value+abs(t[i][0]-t[i][1]))
            default[i] ^= 1
            return
        for bit in [0,1]:
            default[reserved] = bit
            totals = [sum(row[i][v] for i,v in enumerate(default)) for row in (r,t)]
            if max(totals)*10**9>=limit:
                continue
            high = totals.copy()
            for i,v in enumerate(default):
                for c,row in enumerate((r,t)):
                    high[c] = max(high[c],totals[c]-row[i][v]+row[i][1-v])
            if max(high)*10**9<limit:
                count += 1
                if first is None or tuple(default)<first[0]:
                    first = tuple(default),*high
    search(0,base)
    fields = ['-','-','-']
    if first:
        bits,a,b = first
        fields = [','.join(str(i) for i,v in enumerate(bits) if v) or '-',
                  f'{a/(m*n):.14e}',f'{b/(m*n):.14e}']
    return reserved,visited,count,*fields


def boxes(costs,reverse,cap=CAP):
    rows,n,m,ids = canonical(costs)
    x,y = [[p[::-1] if reverse else p for p in row] for row in rows]
    def size(i):
        a,b = abs(x[i][1]-x[i][0]),abs(y[i][1]-y[i][0])
        return a+b if reverse else max(a,b)
    order = sorted(ids,key=size,reverse=True)
    moves = [(x[i][1]-x[i][0],y[i][1]-y[i][0]) for i in order]
    seen = wins = unknown = 0
    def split(j,a,b,c,d):
        nonlocal seen,wins,unknown
        mass = 1<<(len(ids)-j)
        if seen>=cap:
            unknown += mass
            return
        seen += 1
        if max(a,c)*10**9>=-n*m:
            return
        if max(b,d)*10**9 < -n*m:
            wins += mass
            return
        u,v = moves[j]
        for sign in (-1,1):
            i,h = sign*u,sign*v
            split(j+1,a+max(0,i),b+min(0,i),c+max(0,h),d+min(0,h))
    split(0,sum(map(min,x)),sum(map(max,x)),sum(map(min,y)),sum(map(max,y)))
    return seen,wins,wins+unknown


if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleFaultCheckPlan.md').read_bytes()).hexdigest()==PLAN
    name,costs,*_ = next(records())
    assert name=='endpoint'
    print('reserved',*reserve(costs))
    for flag in (False,True):
        print('boxes',int(flag),*boxes(costs,flag))
