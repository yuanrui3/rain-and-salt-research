"""Interval audit of a continuous rime-removal control near the melt boundary."""
from delayed_grid import F,exponential,smooth
from delayed_log import log_bounds
from delayed import np,cell,event,scalar_codes,TIMES

P,R = F(1,15),F(23,100)
GRID = 10**34


def outward(x,upper):
    return F(-((-x*GRID)//1) if upper else (x*GRID)//1,GRID)


def decay(x,upper):
    # Enclose exp(-x) by inverting the opposite positive-exponential bound.
    a,b = exponential(x)
    assert b-a<F(1,10**25)
    return outward(1/(a if upper else b),upper)


def initial(h,a,b,d,upper):
    # upper=True bounds the colder, thicker, more heavily coated state.
    tau = log_bounds(b*h/a)[int(not upper)]/b
    x = outward(a*(F(1,2)-tau),upper)
    assert x>0
    if x>P:
        r = d*(1-decay(R*x/a,not upper))*(x-P)/x
        return x-P,outward(r,upper),F(0)
    wait = log_bounds(b*(P-x)/a)[int(not upper)]/b
    return F(0),F(0),outward(wait,not upper)


def symbol(a,d,start,t,upper):
    depth,r,wait = start
    age = max(F(0),t-wait)
    x = depth+a*age
    frost = d-(d-r)*decay(R*age,not upper)
    j = int(255*smooth(x/F(5,4))+F(1,2))
    k = int(255*F(17,20)*frost*smooth(x/F(8,5))+F(1,2))
    return (min(240,j),k) if j>10 and k else (0,0)


def numeric(m,h):
    z = cell.advance([[float(h),0]],np.array([event(-m,1800)]),0)
    x = -z[0,0]
    z[0,0] += float(P)
    z[0,1] *= max(0.,-z[0,0])/x
    e = np.array([event(-m,t-1800) for t in TIMES])
    out = cell.advance(np.repeat(z,len(TIMES),axis=0),e,0)
    for heat,rime in out:
        j,_,f,_ = scalar_codes(heat,rime)
        yield (min(240,j),f) if j>10 and f else (0,0)


def trace(h,m,a,b,d):
    low,high = (initial(h,a,b,d,u) for u in (False,True))
    result = []
    for stamp,expected in zip(TIMES,numeric(m,h),strict=True):
        t = F(int(stamp)-1800,3600)
        left = symbol(a,d,low,t,False)
        right = symbol(a,d,high,t,True)
        if left!=right:
            raise ArithmeticError('unresolved symbol')
        assert left==expected
        result.append(left)
    return np.array(result)


def run():
    for m in (2,3,4):
        a,b = F(1943+1100*m,8500),F(41652,104650)
        d = F(4,5)*smooth(F(m,3))
        lo,hi = [a*(v-1)/b for v in exponential(b*(F(1,2)-P/a))]
        for bits in (16,32):
            M = 2**bits-1
            i = int(lo*M)
            assert i<lo*M<=hi*M<i+1
            cold,mid,warm = [trace(F(2*i+j,2*M),m,a,b,d) for j in range(3)]
            assert np.all(cold>=mid) and np.all(mid>=warm)
            changed = TIMES[(cold!=warm).any(axis=1)]
            ends = [changed[0],changed[-1]] if len(changed) else ['-','-']
            print(-m,bits,i,len(changed),*ends,
                  *(int((x!=mid).any(axis=1).sum()) for x in (cold,warm)))


if __name__=='__main__':
    run()
