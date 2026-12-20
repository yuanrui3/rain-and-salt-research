"""Attainability of the normal half-chord bound. See Continuation.md."""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from pathlib import Path
from continue_surface import EVENTS, POINTS, field, knots
from enclose import S, Box

HERE = Path(__file__).resolve().parent
GRID = tuple(Q(i,32) for i in range(33))


def reports():
    for line in (HERE/'admissible.txt').read_text().splitlines():
        case,e,x,m,s,*_ = line.split()
        assert case == 'case'
        yield (e,x,m),tuple(tuple(map(Q,k.split(':'))) for k in s.split(','))


def delta(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def dot(a,b):
    """Bounds in units of 1/S². No normalization needed to test signs."""
    lo = hi = 0
    for x,y in zip(a,b,strict=True):
        p = x.lo*y.lo, x.lo*y.hi, x.hi*y.lo, x.hi*y.hi
        lo += min(p)
        hi += max(p)
    return lo,hi


def rms(a,b,divisor=1):
    if a is b:
        return Box(0,0)
    lo = hi = 0
    for v in delta(a,b):
        x,y = v.lo**2,v.hi**2
        lo += 0 if v.lo <= 0 <= v.hi else min(x,y)
        hi += max(x,y)
    n = len(POINTS)*divisor**2
    return Box(isqrt(lo//n), 1+isqrt((hi-1)//n) if hi else 0)


@lru_cache(None)
def pieces(event):
    cuts = knots(event)
    tiles = list(zip(cuts,cuts[1:]))
    d = [field(event,l,r,True) for l,r in tiles]
    return tiles,{(i,j):dot(x,y)[0] for i,x in enumerate(d)
                  for j,y in enumerate(d) if i <= j}


def candidates(parts):
    a,b = parts[0][0],parts[-1][1]
    probe = {t for t in GRID if a <= t <= b}
    for i,(l,r) in enumerate(parts):
        probe.update((l,r,(l+r)/2))
        if i:
            probe.add((parts[i-1][1]+l)/2)
    return sorted(probe)


def control(parts):
    middle = (parts[0][0]+parts[-1][1])/2
    return min((min(h,max(l,middle)) for l,h in parts),
               key=lambda t:(abs(t-middle),t))


def decide(event,parts):
    a,b = parts[0][0],parts[-1][1]
    if a == b or event == 'Clear':
        return 'yes','yes','-','-','constant'
    tiles,bounds = pieces(event)
    ids = [i for i,(l,r) in enumerate(tiles) if l < b and r > a]
    assert ids
    if min(bounds[i,j] for i in ids for j in ids if i <= j) >= 0:
        return 'yes','yes','-','-','derivative'
    u,v = field(event,a,a),field(event,b,b)
    fail = []
    for t in candidates(parts):
        f = field(event,t,t)
        if dot(delta(f,u),delta(v,f))[1] < 0:
            fail.append(t)
    feasible = [t for t in fail if any(l <= t <= r for l,r in parts)]
    two = parts == ((a,a),(b,b))
    return ('yes' if two else ('no' if feasible else '?'),
            'no' if fail else '?',str(feasible[0]) if feasible else '-',
            str(fail[0]) if fail else '-', 'pair' if two else 'scan')


def distances(event,parts):
    a,b = parts[0][0],parts[-1][1]
    t = control(parts)
    if a == b or event == 'Clear':
        return Box(0,0),Box(0,0)
    u,v,w = field(event,a,a),field(event,b,b),field(event,t,t)
    x,y = rms(u,w),rms(v,w)
    return rms(u,v,2),Box(max(x.lo,y.lo),max(x.hi,y.hi))


def compare(r,c):
    diff = c-r
    return 'larger' if diff.lo*10**9 > S else ('within' if diff.hi*10**9 <= S else '?')


def rows():
    for event in EVENTS:
        for key,parts in reports():
            r,c = distances(event,parts)
            yield (event,*key,*decide(event,parts),str(control(parts)),
                   str(r.lo),str(r.hi),str(c.lo),str(c.hi),compare(r,c))


if __name__ == '__main__':
    for row in rows():
        print(*row)
