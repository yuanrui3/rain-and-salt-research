"""Reconstruct the three published paths without changing the greedy partition."""
from pathlib import Path
from fractions import Fraction as Q
import sys
import numpy as np
from field_check import validate
from layout import ideal,convert
from measure import changed,measure,counts
from verify_centers import verify
from replay_witness import check as verify_witnesses
from lengths import bounds

root = Path(__file__).resolve().parents[1]
sys.path.extend(str(root/d) for d in ('normal-geometry','forecast-branch','heat-replay'))
from effective_trace import symbol
from state_replay import support
from state_replay_score import material
from cover import greedy
from enclose import isolate,partition,heat_intervals,smooth
from changes import at_zero
from audit_branch import pack,audit
from joint import combine
from restart_score import cell,event

TIMES = range(0,7201,10)
PRECISIONS = (16,24,32,48)


def reconstruct(m):
    rates = Q(1943+1100*m,8500),Q(41652,104650),Q(4,5)*smooth(Q(m,3))
    forcing = np.array([event(-m,t) for t in TIMES])
    for x,q in zip(cell.rates(forcing),(-rates[0],*rates[1:],Q(23,100)),strict=True):
        np.testing.assert_allclose(x,float(q),atol=1e-14,rtol=0)
    limit,roots = isolate(*rates)
    raw = partition(limit,roots,TIMES)
    intervals = list(heat_intervals(*rates[:2],TIMES,roots,raw))
    initial = at_zero(TIMES,roots)
    cuts,events,reached,rows = changed(initial,raw,intervals,symbol)
    times = {x:tuple(k for k,_,_ in row) for x,row in zip(cuts,events,strict=True)}
    audit(rates,TIMES,raw,intervals,[times.get(x,()) for x in intervals])
    return (cuts,events,reached,rows),(rates,initial,raw,intervals)


def build(trajectories):
    chains = []
    for cuts,events,_,_ in trajectories:
        chains.append([(l,h,[k for k,_,_ in step])
                       for (l,h),step in zip(cuts,events,strict=True)])
    path,shared = combine(chains)
    boundaries = sorted((x for cuts,_,_,_ in trajectories for x in cuts),key=lambda x:x[0])
    assert not shared and len(boundaries)==len(path)
    blocks = greedy(path,tuple(range(len(chains))),2,True)
    return ideal(boundaries,blocks)


def variants(base):
    return {(e,c):convert(base,e,c) for e in (None,*PRECISIONS)
            for c in (None,*PRECISIONS) if e is None or c is None or c==e}


def evaluator(keys,name):
    f = np.array([k/255 for _,k in keys])
    g = np.array([support(j) for j,_ in keys])
    return material(f,g,name)


def run():
    trajectories,data = zip(*(reconstruct(m) for m in (2,3,4)),strict=True)
    assert [len(x[0])+1 for x in trajectories]==[63613,86748,92673]
    assert sum(len(x[0]) for x in trajectories)+1==243032
    base = build(trajectories)
    assert len(base)==27217
    tables = variants(base)
    assert len(tables)==13
    heats = sorted({h for table in tables.values() for _,h in table})
    for rates,initial,raw,intervals in data:
        verify(initial,raw,intervals,heats,lambda xs:pack(rates,TIMES,xs)[0])
    fields = validate(set().union(*(t[2] for t in trajectories)),symbol,evaluator)
    results = {name:[] for name in tables}
    for cuts,events,_,rows in trajectories:
        for edge in (None,*PRECISIONS):
            keys = [name for name in tables if name[0]==edge]
            group = [tables[k] for k in keys]
            values = measure(cuts,events,rows,group,fields)
            for name,out in zip(keys,values,strict=True):
                results[name].append(out)
    assert max(row[0][0] for row in results[None,None])==2
    def replay(m,heats):
        return pack(data[m-2][0],TIMES,heats)[0]
    verify_witnesses(tables,results,replay,symbol)
    return {key:(counts(tables[key]),result,bounds(x for row in result for x in row[2]))
            for key,result in results.items()}
