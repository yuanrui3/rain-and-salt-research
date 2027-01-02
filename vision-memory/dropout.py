"""O1ah. Exact marginal expectations for one missing camera observation."""
from fractions import Fraction as F
from itertools import combinations, product
from functools import lru_cache
import json

METHODS = ('current', 'persistence', 'history', 'fallback')
TIMES = tuple(range(3, 9))  # anchor seconds
TICKS = tuple(range(3, 17))  # half-second samples
CASES = ('event', 'clear', 'artifact')
NOISE = (F(1,4), F(0), F(1,8), F(1,2))
PANELS = {'common': METHODS[:3], 'fallback': ('current', 'fallback')}


def predict(samples, now, gap, p):
    """Only look up available data in the window ending at half-second tick now."""
    if now == gap:
        return (None,)*4
    def calibrated(tick):
        return 1-p if samples[tick] else p
    current = calibrated(now)
    previous = None if gap == now-1 else calibrated(now-1)
    required = range(now-3, now+1)
    if gap in required:
        return current, previous, None, current
    weighted = sum(weight*samples[tick] for weight,tick in zip((8,12,18,27),required))
    history = F(weighted,65)
    return current, previous, history, history


@lru_cache(maxsize=None)
def _integrate(case, p, t, local_gap):
    now = 2*t
    ticks = tuple(range(now-3, now+1))
    clean = tuple(int((case == 'event' and 2*k < 23) or
                      (case == 'artifact' and k == 12)) for k in ticks)
    truth = int(case == 'event' and 4*t < 23)
    total = [[F(0), F(0), F(0)] for _ in METHODS]
    for flips in product((0,1),repeat=4):
        mass = p**sum(flips)*(1-p)**(4-sum(flips))
        obs = {k:b^e for k,b,e in zip(ticks,clean,flips) if k != local_gap}
        for sums,value in zip(total,predict(obs,now,local_gap,p)):
            if value is not None:
                sums[0] += mass
                sums[1] += mass*(value-truth)**2
                sums[2] += mass*int(2*value >= 1)
    if any(m not in (0,1) for m,_,_ in total):
        raise ArithmeticError('partial probability mass')
    return tuple((loss,alarm) if mass else None for mass,loss,alarm in total)


def average(xs):
    return sum(xs,F(0))/len(xs) if xs else None


def summarize(points, methods, endpoints):
    ready = tuple(t for t in TIMES if all(points[m][t] is not None for m in methods))
    support = {'brier':ready}
    support.update({k:tuple(t for t in ts if t in ready) for k,ts in endpoints.items()})
    values = {}
    for m in methods:
        scores = {'brier':average([points[m][t][0] for t in ready])}
        for name,times in endpoints.items():
            kept = support[name]
            scores[name] = None
            if times == kept:
                alarms = [points[m][t][1] for t in kept]
                scores[name] = average([1-x for x in alarms] if name=='miss' else alarms)
        values[m] = scores
    gaps = {}
    for base,other in combinations(methods,2):
        for name in support:
            a,b = values[other][name],values[base][name]
            gaps[f'{other}-{base}/{name}'] = None if a is None or b is None else a-b
    return dict(anchors=support, counts={k:len(v) for k,v in support.items()},
                scores=values, differences=gaps)


def schedule(case,p,gap=None):
    if case not in CASES or type(p) is not F or p not in NOISE:
        raise ValueError('unknown case or inexact probability')
    if gap is not None and (type(gap) is not int or gap not in TICKS):
        raise ValueError('invalid half-second deletion tick')
    endpoints = (dict(miss=(3,4,5),recovery=(6,7)) if case=='event'
                 else dict(false_alarm=TIMES))
    points = {m:{} for m in METHODS}
    for t in TIMES:
        local = gap if gap in range(2*t-3,2*t+1) else None
        for m,x in zip(METHODS,_integrate(case,p,t,local)):
            points[m][t] = x  # Brier loss and probability of a positive vote
    native = {m:tuple(t for t,x in pts.items() if x is not None) for m,pts in points.items()}
    used = tuple(t for t in native['fallback'] if t not in native['history'])
    panels = {key:summarize(points, methods, endpoints) for key,methods in PANELS.items()}
    return dict(gap_tick=gap, scheduled=len(TIMES), native=native,
                eligible={m:len(ts) for m,ts in native.items()},
                substitutions=used, n_substitutions=len(used), points=points, panels=panels,
                added=panels['fallback']['counts']['brier']-panels['common']['counts']['brier'])


def ranges(rows, panel, metric):
    values = {row['gap_tick']:row['panels'][panel]['differences'][metric] for row in rows}
    ref = values.pop(None)
    present = {g:x for g,x in values.items() if x is not None}
    info = dict(reference=ref,defined=len(present),
                unresolved=tuple(g for g,x in values.items() if x is None),
                unchanged=tuple(g for g,x in present.items() if x==ref),
                reversed=tuple(g for g,x in present.items() if ref*x < 0),
                ties=tuple(g for g,x in present.items() if x==0))
    for name,op in (('minimum',min),('maximum',max)):
        v = op(present.values(),default=None)
        info[name] = dict(value=v,ticks=tuple(k for k,x in present.items() if x==v))
    return info


def report(case,p):
    rows = [schedule(case,p,g) for g in (None,*TICKS)]
    contrasts = {key:{metric:ranges(rows,key,metric)
                      for metric in rows[0]['panels'][key]['differences']} for key in PANELS}
    return dict(case=case,p=p,rows=rows,contrasts=contrasts)


if __name__ == '__main__':
    # One exact JSON record per case and noise level. Nothing is written to disk.
    for case in CASES:
        for p in NOISE:
            print(json.dumps(report(case,p),default=str,sort_keys=True))
