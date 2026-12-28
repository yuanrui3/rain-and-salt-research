"""Independent integer enclosures, contrast updates and reverse-tie elimination."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from drift_order_unit import HERE, U, DEN, ERROR, unit, site, get_fields, model, enclose, SCALE


def certified(y):
    n = sum(x*x for x in y)
    result = unit(y)
    for x,k in zip(y,result,strict=True):
        if x>=0:
            assert k>=0 and n*k*k<=x*x*U*U<n*(k+1)**2
        else:
            assert k<0 and n*(k+1)**2<x*x*U*U<=n*k*k
    return result


def contrast(row,y):
    a,b,c,d = row
    return sum(((u-w)-(v-z))**2 for w,z,u,v in zip(y[a],y[b],y[c],y[d],strict=True))


def thresholds(values,rows,limits):
    current = [[t[2] for t in row] for row in limits]
    breaks = defaultdict(list)
    for i,xs in enumerate(values):
        for j,x in enumerate(xs):
            lo,_,hi = limits[i][j]
            if lo!=hi:
                q = (F(x)-F(lo,SCALE))/F(hi-lo,SCALE)
                breaks[q].append((i,j,lo))
    incidence = defaultdict(set)
    for r,(s,row) in enumerate(rows):
        for i in row:
            incidence[i].add(r)
    y = list(map(certified,current))
    def total(indices):
        return sum(rows[r][0]*contrast(rows[r][1],y) for r in indices)
    events = {F(0):total(range(len(rows)))}
    for t,group in sorted(breaks.items()):
        affected = set().union(*(incidence[i] for i,j,x in group))
        before = total(affected)
        for i,j,x in group:
            current[i][j] = x
            y[i] = certified(current[i])
        events[t] = total(affected)-before
    return events


def independent(options,g):
    # Each message holds a lower and upper optimum conditional on its keys.
    sizes = [range(len(opts)) for opts in options]
    factors = []
    for (i,j),v in g.items():
        scope = tuple(sorted({i,j}))
        data = {}
        for x in product(*(sizes[k] for k in scope)):
            value = v*sum(a*b for a,b in zip(options[i][x[0]],options[j][x[-1]],strict=True))
            data[x] = (value,value)
        factors.append((scope,data))
    live = set().union(*(set(scope) for scope,_ in factors))
    while live:
        nb = {t:set() for t in live}
        for scope,_ in factors:
            for i in scope:
                nb[i].update(scope)
        i = min(live,key=lambda t:(len(nb[t]),-t))
        live.remove(i)
        rest = tuple(sorted(nb[i]-{i}))
        assert len(rest)<=4
        selected = [(scope,d) for scope,d in factors if i in scope]
        factors = [(scope,d) for scope,d in factors if i not in scope]
        message = {}
        for x in product(*(sizes[j] for j in rest)):
            state = dict(zip(rest,x,strict=True))
            costs = []
            for b in sizes[i]:
                state[i] = b
                entries = [d[tuple(state[t] for t in scope)] for scope,d in selected]
                costs.append((sum(lo for lo,hi in entries),sum(hi for lo,hi in entries)))
            message[x] = min(lo for lo,hi in costs),max(hi for lo,hi in costs)
        factors.append((rest,message))
    return [sum(d[()][k] for _,d in factors) for k in (0,1)]


assert certified((0,0,-3))==(0,0,-U)
assert certified((2,0,0))==(U,0,0)
certified((-1,2,-3))
try:
    unit((0,0,0))
except ValueError:
    pass
else:
    raise AssertionError('zero normal accepted')
assert F(ERROR,DEN)>=2*(F(8,U)*(8+F(8,U)))
fields,_,arms = get_fields(True)
table,rows,g = model(fields,arms)
pooled = Counter()
results = [0]*5
for j in range(16):
    values = [tuple(map(float,t[j,:3])) for t in table]
    limits = [[enclose(x) for x in v] for v in values]
    options = [[certified(y) for y in product(*(sorted({a,b}) for a,_,b in row))]
               for row in limits]
    costs,events,width = site(values,rows,g)
    assert width==3 and costs[:2]==independent(options,g)
    assert costs[0]>ERROR//16
    assert dict(events)==thresholds(values,rows,limits)
    for k in range(3):
        y = [certified(tuple(t[k] for t in row)) for row in limits]
        assert costs[2+k]==sum(s*contrast(row,y) for s,row in rows)
    pooled.update(events)
    results = [a+b for a,b in zip(results,costs,strict=True)]
scores = []
total = 0
for t in sorted(pooled):
    total += pooled[t]
    scores.append(total)
assert min(scores)>ERROR
report = (HERE/'drift-order-unit.txt').read_text().splitlines()
assert report[0]==f'denominator {164*16*U*U} error {ERROR} width 3'
assert list(map(int,report[2].split()))==results
assert report[3]=='sites positive negative mixed unknown 16 0 0 0'
assert report[4]==f'sweep {len(scores)} {min(scores)} {max(scores)}'
assert report[5]==f'positive negative unknown {len(scores)} 0 0'
