"""Repeated liquid restarts, using a high-precision decreasing graph."""
from decimal import Decimal as D, localcontext
from math import ceil
from heat_reserve import LEVELS
from repeat_save import countdown,remaining
from repeat_save_audit import verify


def delay(a):
    lo,hi = D(0),D(1)
    for _ in range(185):
        x = (lo+hi)/2
        if 510*x*x*(3-2*x)<1:
            lo = x
        else:
            hi = x
    assert 510*lo*lo*(3-2*lo)<1<=510*hi*hi*(3-2*hi)
    return 3600*D('1.25')*(lo+hi)/(2*a)


def inputs(b,levels):
    decay = (-b).exp()
    low,high = D(1357)/8500,D(6857)/8500
    saves = [(x*decay+y)*(1-decay)/b for x,y in ((low,high),(high,low))]
    return [(D(i)+D('.5'))/levels for i in range(levels)]+[D(0),D(1),*saves]


def graph(a,b,centers,times,dt):
    decay = (-b*dt/3600).exp()
    edges = []
    for h,t in zip(centers,times,strict=True):
        after = h*decay-a*(1-decay)/b
        assert (after>0)==(t>dt)
        edges.append(int(after*len(centers)) if after>0 else None)
    return edges,remaining(edges,times,dt)


def metrics(original,reloaded,wait):
    errors = [q-x for x,q in zip(original,reloaded,strict=True)]
    worst = max(map(abs,errors))
    index = next(i for i,e in enumerate(errors) if abs(e)==worst)
    rms = (sum(e*e for e in errors)/len(errors)).sqrt()
    shifts = [ceil((q+wait)/10)-ceil((x+wait)/10) for x,q in zip(original,reloaded,strict=True)]
    return (min(errors),max(errors),worst,rms,index,sum(v!=0 for v in shifts),max(map(abs,shifts))),errors,shifts


def collect():
    a,b = D(5243)/8500,D(41652)/104650
    wait = delay(a)
    heat = inputs(b,LEVELS)
    assert len(heat)==45251 and all(0<=h<=1 for h in heat)
    ref = [3600*(1+b*h/a).ln()/b for h in heat]
    ids = [min(LEVELS-1,int(h*LEVELS)) for h in heat]
    clock = [int(t*10) for t in ref]
    assert max(clock)==clock[LEVELS+1]<LEVELS
    cases = {}
    for dt in (10,60,600):
        edges,repeat = graph(a,b,heat[:LEVELS],ref[:LEVELS],dt)
        paths = {'Once':[ref[i] for i in ids],
                 'Repeat':[repeat[i] for i in ids],
                 'Clock':[countdown(i,dt) for i in clock]}
        assert all(t==D(2*i+1)/20 for t,i in zip(paths['Clock'],clock,strict=True))
        verify(dt,LEVELS,heat,ref,wait,edges,paths)
        for name,path in paths.items():
            summary,errors,ticks = metrics(ref,path,wait)
            if name=='Once':
                assert summary[2]<D('.065')
            if name=='Clock':
                assert summary[2]<=D('.05')
            cases[dt,name] = summary,[(ref[i]+wait,path[i]+wait,errors[i],ticks[i]) for i in (-2,-1)]
    return ref[LEVELS+1],max(clock),cases


def report(cap,last,cases):
    def line(*cells):
        print('| '+' | '.join(map(str,cells))+' |')
    def fmt(x):
        return f'{x:.9f}'
    print('# Timing error after repeated liquid reloads\n')
    print('The [protocol](RepeatSavePlan.md) fixes the cooling law and 45,251 inputs. '
          'Signed errors are predicted minus reference coverage time in seconds. '
          'The last two columns compare observations on the ten-second grid.\n')
    print(f'At maximum heat, the countdown is {fmt(cap)} seconds. '
          f'The largest zero-based clock index is {last} of {LEVELS} available levels.\n')
    print('| Interval (s) | Policy | Minimum | Maximum | Max absolute | RMS | First worst index | Changed ticks (count of inputs) | Largest shift (ticks) |')
    print('|---:|---|---:|---:|---:|---:|---:|---:|---:|')
    for (dt,name),(stats,_) in cases.items():
        line(dt,name,*map(fmt,stats[:4]),*stats[4:])
    verdict = 'exceeded' if cases[10,'Repeat'][0][2]>D('.065') else 'did not exceed'
    print(f'\nAt ten seconds, repeated heat rounding {verdict} the 0.065 second single-reload ceiling.\n')
    print('## Original warm histories\n')
    print('| Interval (s) | Policy | First hour | Reference (s) | Replayed (s) | Error (s) | Shift (ticks) |')
    print('|---:|---|---|---:|---:|---:|---:|')
    for (dt,name),(_,saves) in cases.items():
        for history,row in zip(('Mild','Strong'),saves,strict=True):
            line(dt,name,history,*map(fmt,row[:3]),row[3])
    print('\nClock assumes known constant cooling. These results concern the continuous '
          'synthetic cell until freezing, followed by an exact delay. They do not certify '
          'a restart on ice or under changing weather. Run `python normal-geometry/repeat_save_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    with localcontext() as ctx:
        ctx.prec = 65
        report(*collect())
