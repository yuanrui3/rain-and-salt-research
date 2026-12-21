"""Attainable vectors with one shared threshold per allowable gap."""
from fractions import Fraction as F
from bisect import bisect_right

TARGETS = ('frost','rough','normal')
RULES = {'upper':None,'middle':None,
         **{name+'_'+side:((i,s),) for i,name in enumerate(TARGETS)
            for side,s in [('min',1),('max',-1)]},
         **{'frost_then_'+name+'_'+side:((0,1),(i,s))
            for i,name in enumerate(TARGETS) if i for side,s in [('min',1),('max',-1)]}}


def options(ticks,ranges,delta):
    """Moving a cut to tick t raises the code at readings x >= t and x < hi."""
    events = [{} for _ in ranges]
    upper = [b for a,b in ranges]
    for x,v in zip(ticks,delta,strict=True):
        i = bisect_right(upper,x)
        if i==len(upper) or x<ranges[i][0]:
            assert not any(v)
            continue
        values = events[i].setdefault(x,[F(0)]*3)
        for j in range(3):
            values[j] += v[j]
    for (lo,hi),table in zip(ranges,events,strict=True):
        current = [F(0)]*3
        choices = {}
        for x in sorted(table,reverse=True):
            choices[x+1] = tuple(current)
            current = [a+b for a,b in zip(current,table[x],strict=True)]
        choices[lo] = tuple(current)
        yield choices


def solve(ticks,ranges,delta):
    hi = tuple(u for l,u in ranges)
    lo = tuple(l for l,u in ranges)
    assert all(0<l<=u<=65536 for l,u in ranges) and all(a<b for a,b in zip(hi,lo[1:]))
    paths = {name:[] for name in RULES}
    for i,choices in enumerate(options(ticks,ranges,delta)):
        # Direct independent sums for each legal change of label.
        indices = [j for j,x in enumerate(ticks) if lo[i]<=x<hi[i]]
        assert set(choices)=={lo[i]}|{ticks[j]+1 for j in indices}
        for k,row in choices.items():
            active = [j for j in indices if ticks[j]>=k]
            assert row==tuple(sum(delta[j][z] for j in active) for z in range(3))
        for name,terms in RULES.items():
            if name=='upper':
                k = hi[i]
            elif name=='middle':
                k = (hi[i]+lo[i])//2
            else:
                k = min(choices,key=lambda p:(tuple(s*choices[p][z] for z,s in terms),p))
            paths[name].append(k)
    return {k:tuple(v) for k,v in paths.items()}


def total(ticks,ranges,low,high):
    delta = [tuple(F(y)-F(x) for x,y in zip(a,b,strict=True)) for a,b in zip(low,high,strict=True)]
    paths = solve(ticks,ranges,delta)
    rows = {}
    for name,path in paths.items():
        chosen = []
        for i,t in enumerate(ticks):
            shift = sum(l<=t for l in path)-sum(u<=t for _,u in ranges)
            assert shift in (0,1)
            chosen.append(high[i] if shift else low[i])
        rows[name] = tuple(sum(map(F,col),F(0)) for col in zip(*chosen,strict=True))
    for name,terms in RULES.items():
        if terms:
            key = lambda k:tuple(s*rows[k][z] for z,s in terms)
            assert key(name)==min(map(key,rows))
    return paths,rows
