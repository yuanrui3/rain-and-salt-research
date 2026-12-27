"""Exact sampling designs for invented, integer-time input intervals."""
from itertools import combinations

TIMES = range(12)
ALL = (1<<12)-1
TARGET = (2,4)


def histories(kind):
    assert kind in ('plan','common','split')
    for n in ((2,4) if kind=='split' else (2,)):
        for edges in combinations(TIMES,n):
            yield edges,sum((1<<b)-(1<<a) for a,b in zip(edges[::2],edges[1::2]))


def constraints(kind,duration):
    items = dict(histories(kind))
    pairs = combinations(items,2) if kind=='common' else ((TARGET,b) for b in items if b!=TARGET)
    result = {}
    for a,b in pairs:
        x,y = items[a],items[b]
        if not duration or x.bit_count()==y.bit_count():
            result.setdefault(x^y,(a,b))
    return result


def designs(kind,duration,loss):
    pairs = constraints(kind,duration)
    order = sorted(pairs,key=int.bit_count)
    masks = {mask for mask in range(ALL+1)
             if all((mask&delta).bit_count()>loss for delta in order)}
    if not masks:
        assert order[0].bit_count()<=loss
        return masks,pairs[order[0]]
    return masks,None
