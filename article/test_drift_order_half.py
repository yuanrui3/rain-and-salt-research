"""Factor covariance and replay checks independent of integer elimination."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import numpy as np
from drift_order_half import (get_fields,model,HERE,DEN,SCALE,tables,sweep,
                              moments,replay,dot,curve,normalize,enclose)


def covariance(g,opts,p):
    # Sum each factor's variance and twice all pairwise covariances.
    weights = [np.array(ps,dtype=object) for ps in p]
    past = defaultdict(list)
    mean = var = interaction = F(0)
    for (i,j),v in g.items():
        x = np.array(opts[i],dtype=object)
        y = np.array(opts[j],dtype=object)
        prob = weights[i] if i==j else np.outer(weights[i],weights[j])
        values = v*((x*x).sum(axis=1) if i==j else x@y.T)
        base = values.flat[0]
        values -= base
        m = (values*prob).sum()
        mean += base+m
        values -= m
        own = (prob*values**2).sum()
        var += own
        projections = {i:values} if i==j else {i:values@weights[j],j:weights[i]@values}
        for key,q in projections.items():
            var += 2*sum((q*other*weights[key]).sum() for other in past[key])
            past[key].append(q)
        if i!=j:
            interaction += own-sum((weights[k]*a*a).sum() for k,a in projections.items())
    return mean,var,interaction


def oracle(values,rows):
    # Switch all equal breaks together, using direct four-cell evaluation.
    groups = defaultdict(list)
    y = []
    for i,v in enumerate(values):
        row = []
        for j,x in enumerate(v):
            a,_,b = enclose(x)
            row.append(b)
            if a!=b:
                groups[(F(x)-F(a,SCALE))/F(b-a,SCALE)].append((i,j,a))
        y.append(row)
    incidence = defaultdict(set)
    for n,(_,row) in enumerate(rows):
        for i in row:
            incidence[i].add(n)
    def cook(x):
        return tuple(int(float(v)*SCALE) for v in normalize(np.array(x),'half'))
    z = list(map(cook,y))
    out = {F(0):replay(rows,z)}
    for t,group in sorted(groups.items()):
        touched = set().union(*(incidence[i] for i,j,x in group))
        local = [rows[k] for k in touched]
        old = replay(local,z)
        for i,j,x in group:
            y[i][j] = x
            z[i] = cook(y[i])
        out[t] = replay(local,z)-old
    return out


toy = [(1,(0,0,1,2)),(-1,(1,0,0,1))]
g = {(1,1):-3,(2,2):1,(1,2):-2,(0,0):-4,(0,1):8}
opts = [[(-2,1),(2,-1)],[(1,-1),(0,2)],[(1,1),(3,-2)]]
weights = [[F(1,4),F(3,4)],[F(1,2)]*2,[F(5,8),F(3,8)]]
e = e2 = F(0)
for idx in product(range(2),repeat=3):
    z = [opts[i][k] for i,k in enumerate(idx)]
    prob = weights[0][idx[0]]*weights[1][idx[1]]*weights[2][idx[2]]
    x = replay(toy,z)
    assert x==sum(c*dot(z[i],z[j]) for (i,j),c in g.items())
    e += prob*x
    e2 += prob*x*x
assert moments(g,opts,weights)[:2]==(e,e2-e*e)
assert moments({(0,0):1},[[(1,0)]],[[F(1)]])==(1,0,0)
example = [(1+2**-11,-1-2**-11,0.),(0.,0.,1.),(0.,1.,0.)]
_,_,levels,changes,result,_ = tables(example)
assert len(changes)==1 and dict(sweep(g,levels,changes,result))==oracle(example,toy)

fields,_,arms = get_fields(True)
table,rows,g = model(fields,arms)
pooled = Counter()
total = np.zeros(3,dtype=object)
lo = hi = nearest = 0
for j in range(16):
    values = [tuple(map(float,t[j,:3])) for t in table]
    opts,p,levels,changes,result,y = tables(values)
    for v,options,ps in zip(values,levels,p,strict=True):
        for c,x in enumerate(v):
            assert sum(z[c]*w for z,w in zip(options,ps,strict=True))==F(x)*SCALE
    actual = covariance(g,opts,p)
    assert actual==moments(g,opts,p)
    total += actual
    nearest += replay(rows,y)
    delta = oracle(values,rows)
    assert dict(sweep(g,levels,changes,result))==delta
    pooled.update(delta)
    scores = curve(delta).values()
    lo += min(scores)
    hi += max(scores)
lines = (HERE/'drift-order-half.txt').read_text().splitlines()
raw = (HERE/'drift-order-arithmetic.txt').read_text().splitlines()
scale = int(raw[0].split()[1])
lower,upper,control = [F(int(z),scale)*DEN for z in raw[4].split()[1:4]]
assert lower<=lo<=hi<=upper and control==nearest
assert lines[0]==f'denominator {DEN} nearest {nearest}'
data = curve(pooled)
a,b = min(data,key=data.get),max(data,key=data.get)
assert lines[1]==f'common {len(data)} {data[a]} {a} {data[b]} {b}'
assert len(data)==8954 and lo>0 and lo<=data[a]<=data[b]<=hi
assert lines[2]=='positive zero negative 8954 0 0'
assert lines[3]==f'by_site {lo} {hi}'
m,v,w = map(float,total)
assert m>0
np.testing.assert_allclose([m/DEN,np.sqrt(v)/DEN,w/v,v/(v+m*m)],
                           list(map(float,lines[5].split())),rtol=1e-9,atol=0)
