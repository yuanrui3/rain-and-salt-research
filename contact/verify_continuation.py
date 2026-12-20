"""Check signed normal responses, derivative bounds and every decision."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import dist, sqrt
from pathlib import Path
import reference
import continuation as study
import continue_surface as model
from enclose import S

HERE = Path(__file__).resolve().parent
LOSSES = dict(Dry=16, Hold=0, Wash=0, Left=28, Right=59.5, Clear=0)
GRID = [Q(i,32) for i in range(33)]


def point(b):
    return (b.lo+b.hi)/(2*S)


def level(x,y,t,s,event):
    z = reference.thickness(x,y,8,s)
    if y >= 0:
        z -= float(t/32 if x <= 0 else (1-t)*9/256)
    if event == 'Clear':
        return 0.
    z = max(0., z-LOSSES[event]/256)
    return z/2 if event == 'Wash' and x <= 0 else z


def close(actual, reference_value, tolerance=1e-10):
    assert abs(actual-reference_value) <= tolerance


@lru_cache(1024)
def oracle(event,t):
    normal, rough = [],[]
    for x,y in reference.POINTS:
        z = [level(x,y,t,s,event) for s in (False,True)]
        p,q = [reference.surface(x,y,h) for h in z]
        normal.extend(v-u for u,v in zip(p[:3],q[:3],strict=True))
        rough.append(q[-1]-p[-1])
    return tuple(normal),tuple(rough)


def varying(values):
    return tuple(values[3*i+k] for i,(x,y) in enumerate(reference.POINTS)
                 if y >= 0 and reference.inside(x,y) for k in range(3))


@lru_cache(1024)
def checked(event,t):
    n,r = oracle(event,t)
    for x,y in model.VARY:
        for s in (False,True):
            close(point(model.depth(x,y,s,event,t,t)[0]),level(x,y,t,s,event))
    for actual,expected in zip(model.field(event,t,t),varying(n),strict=True):
        close(point(actual),expected)
    return n,r


def product_min(u,v):
    # Minimize over v at each of the two endpoints of u.
    return min(x*(v.lo if x >= 0 else v.hi) for x in (u.lo,u.hi))


def certify_tiles(event):
    tiles,lower = study.pieces(event)
    assert tiles == [(Q(i,16),Q(i+1,16)) for i in range(16)]
    derivative = []
    for a,b in tiles:
        t = (a+b)/2
        hull = model.field(event,a,b,True)
        derivative.append(hull)
        small = model.field(event,t,t,True)
        eps = Q(1,100000)
        left,right = [varying(oracle(event,u)[0]) for u in (t-eps,t+eps)]
        for bound,d,l,r in zip(hull,small,left,right,strict=True):
            close(point(d),(r-l)/(2*float(eps)),1e-7)
            assert 2*bound.lo <= d.lo+d.hi <= 2*bound.hi
    pairs = set()
    for i,u in enumerate(derivative):
        for j,v in enumerate(derivative):
            if i > j:
                continue
            lo = sum(product_min(x,y) for x,y in zip(u,v,strict=True))
            assert lo == lower[i,j]
            if lo < 0:
                pairs.add((i,j))
    return pairs


def check_grid(event):
    maps = [checked(event,t) for t in GRID]
    for i,(x,y) in enumerate(reference.POINTS):
        r = [v[i] for _,v in maps]
        direction = -1 if x <= 0 else 1
        assert all((b-a)*direction >= -1e-12 for a,b in zip(r,r[1:]))
        if y < 0 or not reference.inside(x,y):
            assert len({v[3*i:3*i+3] for v,_ in maps}) == 1
    if event == 'Clear':
        assert all(z == 0 for n,r in maps for z in n+r)


def scan(event,spans,a,b):
    ends = [x for s in spans for x in s]
    tests = sorted({*ends,*GRID,*((l+r)/2 for l,r in zip(ends,ends[1:]))})
    u,v = [model.field(event,t,t) for t in (a,b)]
    hits = []
    for t in tests:
        if not a <= t <= b:
            continue
        w = model.field(event,t,t)
        negative = sum(product_min(x-z,y-z) for x,y,z in zip(u,v,w,strict=True))
        if negative > 0:
            # Both factors point outward, the opposite of the study sign.
            x,y,z = (checked(event,q)[0] for q in (a,b,t))
            assert sum((p-r)*(q-r) for p,q,r in zip(x,y,z,strict=True)) > 0
            hits.append(t)
    return hits


def audit_row(row,spans,bad):
    event,_,_,_,actual,hull,s,h,why,mid,lo,hi,cl,ch,flag = row
    a,b = spans[0][0],spans[-1][-1]
    m = (a+b)/2
    valid = lambda t:any(l <= t <= r for l,r in spans)
    options = [v for pair in spans for v in pair]
    t = m if valid(m) else min(options,key=lambda q:(abs(m-q),q))
    assert Q(mid) == t
    u,v,w = [checked(event,q)[0] for q in (a,b,t)]
    r,c = dist(u,v)/(2*sqrt(221)),max(dist(u,w),dist(v,w))/sqrt(221)
    lo,hi,cl,ch = map(int,(lo,hi,cl,ch))
    assert 0 <= lo <= hi and 0 <= cl <= ch
    for bound,value in ((lo,r),(hi,r),(cl,c),(ch,c)):
        close(bound/S,value)
    threshold = Q(1,10**9)
    label = 'larger' if Q(cl-hi,S) > threshold else (
        'within' if Q(ch-lo,S) <= threshold else '?')
    assert flag == label
    if abs(c-r-1e-9) > 1e-12:
        assert label == ('larger' if c-r > 1e-9 else 'within')
    failures = []
    if a == b or event == 'Clear':
        method = 'constant'
    elif not any((i+1) > 16*a and j < 16*b for i,j in bad):
        method = 'derivative'
    else:
        method = 'pair' if set(options) == {a,b} and len(spans)==2 else 'scan'
        failures = scan(event,spans,a,b)
    assert method == why
    real = list(filter(valid,failures))
    assert s == (str(real[0]) if real else '-')
    assert h == (str(failures[0]) if failures else '-')
    assert hull == ('no' if failures else '?' if method in ('pair','scan') else 'yes')
    assert actual == ('no' if real else '?' if method == 'scan' else 'yes')


def verify(lines):
    archive = {}
    for line in (HERE/'admissible.txt').read_text().splitlines():
        _,e,x,m,intervals,*_ = line.split()
        archive[e,x,m] = [tuple(Q(t) for t in p.split(':')) for p in intervals.split(',')]
    assert len(archive) == 260
    assert model.VARY == [p for p in reference.POINTS if p[1] >= 0 and reference.inside(*p)]
    expected = set(product(LOSSES,archive))
    bad = {}
    for event in LOSSES:
        check_grid(event)
        bad[event] = certify_tiles(event)
    for raw in lines:
        row = raw.split()
        event,key = row[0],tuple(row[1:4])
        expected.remove((event,key))
        audit_row(row,archive[key],bad[event])
    assert not expected


if __name__ == '__main__':
    verify((HERE/'continuation.txt').read_text().splitlines())
    print('PASS depth, signed maps, derivative pairs, controls and 1560 reports')
