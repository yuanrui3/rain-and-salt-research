"""Exact moisture on a triangulated bank under a prescribed source history."""
from fractions import Fraction as F
from itertools import permutations
from typing import NamedTuple

from passage import SITES, thresholds, traverse, triangle_graph
from shore import block, combine
from storage import sequence

SCHEDULES = {'open':(True,)*6, 'opening':(False,)*3+(True,)*3, 'closed':(False,)*6}
METHODS = ('height','initial','final','timestamps','intervals')


class State(NamedTuple):
    last: tuple
    profile: tuple


def histories():
    return sorted(set(permutations((-3,-2,0,0,2,3))))


def geometry():
    graphs = {o:triangle_graph(o) for o in (False,True)}
    costs = {o:thresholds(o) for o in graphs}
    for o,g in graphs.items():
        assert sum(map(len,g.values()))==66
        assert all(g[j][i]==w for i,row in g.items() for j,w in row.items())
        for z in range(5):
            expected = {p for p,h in zip(SITES,costs[o],strict=True) if h<=z}
            assert traverse(g,z)==expected
    leak = triangle_graph(False,leak=True)
    levels = [z for z in range(5) if traverse(graphs[False],z)!=traverse(leak,z)]
    assert levels
    return graphs,costs,levels


def ledger(events):
    v = spill = unmet = 0
    stages = []
    for t,q in enumerate(events,1):
        raw = v+q
        v = min(4,max(0,raw))
        spill += max(0,raw-4)
        unmet += max(0,-raw)
        stages.append(v)
        assert v+spill-unmet == sum(events[:t])
        assert (v,spill,unmet) == sequence(4,events[:t]).read(4,0)
    return stages,spill


def direct(stages,schedule,graphs):
    last = [None]*16
    values = [F(0)]*16
    for t,(level,opened) in enumerate(zip(stages,schedule,strict=True),1):
        reach = traverse(graphs[opened],level)
        for i,p in enumerate(SITES):
            if p in reach:
                last[i] = t
                values[i] = F(1)
            else:
                values[i] /= 2
    return State(tuple(last),tuple(values))


def restore(records,limits):
    last = [None]*16
    for tick,z in records:
        for i,h in enumerate(limits[tick-1]):
            if z>=h:
                last[i] = tick
    return State(tuple(last),tuple(F(0) if t is None else F(1,2**(6-t)) for t in last))


def intervals(events,mask,schedule):
    # Merge only inside each constant-geometry interval.
    start = volume = 0
    finished = segment = ()
    for end in range(1,7):
        boundary = end==6 or schedule[end-1]!=schedule[end]
        if not boundary and not mask & (1<<(end-1)):
            continue
        chunk = events[start:end]
        recent,_ = block(chunk,start,volume,1)
        volume = sequence(4,chunk).read(4,volume)[0]
        segment = combine(segment,recent)
        if boundary:
            finished += segment
            segment = ()
        start = end
    return finished


def compare(events,stages,schedule,graphs,costs):
    ref = direct(stages,schedule,graphs)
    local = tuple(1+abs(y-1) for x,y in SITES)
    limits = [costs[o] for o in schedule]
    all_ticks = tuple(enumerate(stages,1))
    global_records,_ = block(events,0,0,1)
    separate = intervals(events,0,schedule)
    results = {
        'height':restore(all_ticks,[local]*6),
        'initial':restore(all_ticks,[limits[0]]*6),
        'final':restore(all_ticks,[limits[-1]]*6),
        'timestamps':restore(global_records,limits),
        'intervals':restore(separate,limits),
    }
    assert results['timestamps']==results['intervals']==ref
    if schedule[0]==schedule[-1]:
        assert results['initial']==results['final']==ref
    else:
        assert all(a<=b<=c for a,b,c in zip(results['initial'].profile,ref.profile,
                                            results['final'].profile,strict=True))
    forced = sum(1<<i for i in range(5) if schedule[i]!=schedule[i+1])
    unique = set()
    for mask in range(32):
        unique.add(mask|forced)
        records = intervals(events,mask,schedule)
        assert records==separate and restore(records,limits)==ref
    assert len(unique)==(16 if forced else 32)
    return ref,results,len(unique),len(separate)
