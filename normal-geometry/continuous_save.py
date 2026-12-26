"""Lebesgue lengths on initial heat, using predicted time cells."""
from decimal import Decimal as D,localcontext
from math import ceil,floor
from heat_reserve import LEVELS
from repeat_save_score import delay,graph
from observation_cells import lengths


def measure(bounds,times,pred,wait,inverse):
    early = late = same = worst = D(0)
    shift = 0
    limits = {}
    def threshold(k):
        if k not in limits:
            limits[k] = inverse(max(D(0),10*k-wait))
        return limits[k]
    for l,r,t,u,p in zip(bounds[:-1],bounds[1:],times[:-1],times[1:],pred,strict=True):
        assert t<u
        k = ceil((p+wait)/10)
        e,a,s = lengths(l,r,threshold(k-1),threshold(k))
        assert min(e,a,s)>=0
        early += e
        late += a
        same += s
        low,high = floor((t+wait)/10)+1,ceil((u+wait)/10)
        shift = max(shift,abs(low-k),abs(high-k))
        worst = max(worst,abs(t-p),abs(u-p))
    assert bounds[0]==0 and bounds[-1]==1 and abs(early+late+same-1)<D('1e-56')
    return early,late,shift,worst


def collect():
    from continuous_save_audit import independent
    a,b = D(5243)/8500,D(41652)/104650
    wait = delay(a)
    def time(h):
        return 3600*(1+b*h/a).ln()/b
    def inverse(t):
        return a*((b*t/3600).exp()-1)/b
    bounds = [D(i)/LEVELS for i in range(LEVELS+1)]
    times = [time(h) for h in bounds]
    centers = [(D(i)+D('.5'))/LEVELS for i in range(LEVELS)]
    once = [time(h) for h in centers]
    n = ceil(times[-1]*10)
    assert n<=LEVELS
    ct = [D(i)/10 for i in range(n)]+[times[-1]]
    cb = [inverse(t) for t in ct[:-1]]+[D(1)]
    clock = [t+D('.05') for t in ct[:-1]]
    cases = {}
    for dt in (10,60,600):
        _,repeat = graph(a,b,centers,once,dt)
        audit = independent(dt,LEVELS)
        for name,grid,ts,pred in [('Once',bounds,times,once),('Repeat',bounds,times,repeat),('Clock',cb,ct,clock)]:
            result = measure(grid,ts,pred,wait,inverse)
            for x,y,tol in zip(result,audit[name],(1e-9,1e-9,0.,1e-7),strict=True):
                assert abs(float(x)-y)<=tol,(dt,name,x,y)
            cases[dt,name] = result
    return cases


def report(cases):
    print('# Initial heat intervals with a changed observation\n')
    print('The [protocol](ContinuousSavePlan.md) assigns uniform length to the initial heat interval [0,1]. '
          'Earlier and later refer to predicted first coverage relative to the full-state ten-second observations. '
          'The last column uses continuous crossing time.\n')
    print('| Interval (s) | Policy | Earlier | Later | Changed | Max shift (ticks) | Supremum error (s) |')
    print('|---:|---|---:|---:|---:|---:|---:|')
    for (dt,name),(e,l,k,w) in cases.items():
        print(f'| {dt} | {name} | {e:.9f} | {l:.9f} | {e+l:.9f} | {k} | {w:.9f} |')
    diff = sum(cases[10,'Repeat'][:2])-sum(cases[10,'Once'][:2])
    print(f'\nAt ten seconds, Repeat minus Once is {100*diff:+.9f} percentage points. '
          'The continuous interval removes the special alignment of the [original grid](RepeatSaveResults.md) '
          'with heat midpoints. Clock assumes known constant cooling. These lengths do not estimate '
          'frequencies in weather or gameplay. Run `python normal-geometry/continuous_save.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    with localcontext() as ctx:
        ctx.prec = 65
        report(collect())
