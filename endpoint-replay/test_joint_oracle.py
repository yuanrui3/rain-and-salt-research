"""Exhaust small coupled histories against a separate brute-force display."""
from fractions import Fraction as Q
from itertools import combinations,product
from math import dist,hypot,sin,cos
from display_table import build
from display_peak import peak
from endpoint_bytes import M

# Four successive transitions, independently assigned to two times per forecast.
# The overlapping cells distinguish impossible histories from simultaneous errors.
heats = [Q(1,2*M),Q(3,4*M),Q(5,2*M),Q(9,2*M)]


def branch(keys,m):
    cuts,steps = [],[]
    rows = [[(0,0)],[(0,0)]]
    for (owner,t),x in zip(keys,heats,strict=True):
        if owner!=m:
            continue
        cuts.append((x,x))
        label = rows[t][-1][1]
        steps.append([(t,label,label+1)])
        rows[t].append((len(cuts),label+1))
    return cuts,steps,rows


def exhaustive(keys):
    # Count changes directly in each interval. Try all representable boundaries
    # before the final cut, ignoring later boundaries which split no changes.
    for n in range(5):
        for points in combinations(range(1,5),n):
            endpoints = [Q(0),*(Q(q,M) for q in points),Q(1)]
            sets = [[k for k,x in zip(keys,heats,strict=True) if l<x<h]
                    for l,h in zip(endpoints,endpoints[1:])]
            if all(len(s)==len(set(s)) for s in sets):
                return endpoints
    return None


def direct(keys,m,fields,channel,boundaries):
    worst = 0.
    for l,h in zip(boundaries,boundaries[1:]):
        for k in (0,1):
            def target(q):
                return sum(key==(m,k) and x<q for key,x in zip(keys,heats,strict=True))
            samples = [l,h]+[(x+y)/2 for x,y in zip(heats,heats[1:]) if l<x<y<h]
            for site,(a,b) in enumerate(zip(fields[target(l)],fields[target(h)],strict=True)):
                v = [x+y for x,y in zip(a,b,strict=True)]
                center = [x/(2 if channel else hypot(*v)) for x in v]
                worst = max(worst,max(dist(fields[target(q)][site],center) for q in samples))
    return worst


directions = {i:[(cos(.02*i*j),sin(.02*i*j),0.) for j in range(16)] for i in range(5)}
rough = {i:[(((i+j)%5)/5.,) for j in range(16)] for i in range(5)}
counts = {'collision':0,'fits':0}
for keys in product(list(product((2,3),(0,1))),repeat=4):
    data = {m:branch(keys,m) for m in (2,3)}
    status,detail = build(data)
    counts[status] += 1
    oracle = exhaustive(keys)
    if oracle is None:
        assert status=='collision'
        continue
    assert status=='fits' and detail[0]==len(oracle)-1
    for m,(_,steps,_) in data.items():
        if steps:
            for c,fields in enumerate((directions,rough)):
                value,actual = peak(steps,(fields,fields),c)
                assert abs(direct(keys,m,fields,c,oracle)-actual)<1e-12
assert counts=={'collision':64,'fits':192}
print('PASS 256 joint histories, including 64 impossible grids and 192 direct replays')
