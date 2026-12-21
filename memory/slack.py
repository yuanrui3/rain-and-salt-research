"""Extremal costs among tables giving identical labels on training inputs."""
from bisect import bisect_right
from stable import greedy
from separate import minimum

STOP = 65537


def fit(pairs):
    ordered = sorted(pairs)
    ticks = sorted({v for pair in ordered for v in pair})
    rank = {v:i for i,v in enumerate(ticks)}
    cuts = greedy([(a,b) for a,b in ordered if a<b])
    assert minimum(ordered)[1]==len(cuts)
    return [(ticks[rank[t]-1]+1,t) for t in cuts]


def layers(ranges,items):
    points = {x+1 for a,b,_ in items for x in (a,b)}
    last = 0
    for lo,hi in ranges:
        if not last<lo<=hi<STOP:
            raise ValueError('disjoint ordered cut intervals required')
        yield sorted({lo}|{x for x in points if lo<x<=hi})
        last = hi


def replay(path,items):
    return sum(w for a,b,w in items if bisect_right(path,a)==bisect_right(path,b))


def extrema(ranges,items):
    if any(not 0<=a<=b<STOP or w<0 for a,b,w in items):
        raise ValueError('invalid interval or cost')
    # Negative and positive costs give the same deterministic tie rule.
    states = {0:((0,()),(0,()))}
    for options in [*layers(ranges,items),[STOP]]:
        nxt = {}
        for y in options:
            candidates = [[],[]]
            # Descending x grows the set of pairs inside the cell.
            active = sorted(((a,w) for a,b,w in items if b<y))
            subtotal = 0
            for x in sorted(states,reverse=True):
                while active and active[-1][0]>=x:
                    subtotal += active.pop()[1]
                for i,(cost,path) in enumerate(states[x]):
                    candidates[i].append((cost+(-subtotal if i else subtotal),path+(y,)))
            nxt[y] = tuple(min(row) for row in candidates)
        states = nxt
    (small,p),(negative,q) = states[STOP]
    assert small==replay(p[:-1],items) and -negative==replay(q[:-1],items)
    return (small,p[:-1]),(-negative,q[:-1])
