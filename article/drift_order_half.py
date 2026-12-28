"""Two restricted choices of half rounding tables after signed cancellation."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod, sqrt
import numpy as np
from drift_order_arithmetic import HERE, SCALE, get_fields, model, normalize, enclose, replay
from drift_order_cut import curve

PLAN = '8dd28a3278d890f3178d79af01791c321dc440a9e796889ea47ba08e789478f5'
DEN = SCALE**2*164*16


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def tables(values):
    bins = [[enclose(x) for x in row] for row in values]
    levels = []
    probs = []
    changes = defaultdict(list)
    for i,row in enumerate(bins):
        choices = []
        for j,(a,m,b) in enumerate(row):
            if a==b:
                choices.append([(a,F(1))])
            else:
                p = (F(values[i][j])*SCALE-a)/(b-a)
                assert 0<p<1
                changes[p].append((i,j,a))
                choices.append([(a,1-p),(b,p)])
        outcomes = list(product(*choices))
        levels.append([tuple(x for x,p in item) for item in outcomes])
        probs.append([prod(p for x,p in item) for item in outcomes])
        assert sum(probs[-1])==1
    raw = [y for options in levels for y in options]
    cooked = normalize(np.array(raw).T,'half').T
    results = {a:tuple(int(float(z)*SCALE) for z in b) for a,b in zip(raw,cooked,strict=True)}
    opts = [[results[y] for y in choices] for choices in levels]
    near = [results[tuple(m for a,m,b in row)] for row in bins]
    return opts,probs,levels,changes,results,near


def sweep(g,levels,changes,results):
    current = [list(v[-1]) for v in levels]
    y = [results[tuple(t)] for t in current]
    adj = defaultdict(list)
    events = Counter({F(0):0})
    for (i,j),v in g.items():
        events[0] += v*dot(y[i],y[j])
        adj[i].append((j,v))
        if i!=j:
            adj[j].append((i,v))
    for t,group in sorted(changes.items()):
        for i,c,a in group:
            current[i][c] = a
            z = results[tuple(current[i])]
            events[t] += sum(v*(dot(z,z if i==j else y[j])-dot(y[i],y[j])) for j,v in adj[i])
            y[i] = z
    return events


def moments(g,opts,probs):
    # Scale all key probabilities by one common dyadic denominator.
    scale = max(p.denominator for ps in probs for p in ps)
    weights = [[int(p*scale) for p in ps] for ps in probs]
    assert all(sum(row)==scale for row in weights)
    mu = [[sum(w*x for w,x in zip(ws,col,strict=True)) for col in zip(*ys,strict=True)]
          for ys,ws in zip(opts,weights,strict=True)]
    linear = [[0]*len(v) for v in opts]
    mean = interaction = 0
    for (i,j),v in g.items():
        if i==j:
            diag = [v*dot(x,x) for x in opts[i]]
            center = dot(diag,weights[i])
            mean += center*scale
            for k,cost in enumerate(diag):
                linear[i][k] += (cost*scale-center)*scale
        else:
            base = v*dot(mu[i],mu[j])
            mean += base
            a = [v*dot(x,mu[j]) for x in opts[i]]
            b = [v*dot(mu[i],y) for y in opts[j]]
            for key,side in ((i,a),(j,b)):
                for k,cost in enumerate(side):
                    linear[key][k] += cost*scale-base
            for k,x in enumerate(opts[i]):
                for l,y in enumerate(opts[j]):
                    residual = v*dot(x,y)*scale**2-(a[k]+b[l])*scale+base
                    interaction += weights[i][k]*weights[j][l]*residual**2
    first = sum(dot(ws,[x*x for x in f]) for ws,f in zip(weights,linear,strict=True))
    return F(mean,scale**2), F(first,scale**5)+F(interaction,scale**6), F(interaction,scale**6)


def main():
    assert __debug__ and sha256((HERE/'DriftOrderHalfPlan.md').read_bytes()).hexdigest()==PLAN
    fields,_,arms = get_fields(True)
    table,rows,g = model(fields,arms)
    pooled = Counter()
    low = high = near = 0
    mean = variance = interaction = F(0)
    for j in range(16):
        opts,p,levels,changes,results,y = tables([tuple(map(float,t[j,:3])) for t in table])
        m,v,w = moments(g,opts,p)
        mean += m
        variance += v
        interaction += w
        events = sweep(g,levels,changes,results)
        pooled.update(events)
        scores = curve(events).values()
        low += min(scores)
        high += max(scores)
        near += replay(rows,y)
    data = curve(pooled)
    a,b = min(data,key=data.get),max(data,key=data.get)
    risk = variance/(variance+mean**2) if mean>0 else F(1)
    print('denominator',DEN,'nearest',near)
    print('common',len(data),data[a],a,data[b],b)
    print('positive zero negative',*(sum((x>0)-(x<0)==s for x in data.values()) for s in [1,0,-1]))
    print('by_site',low,high)
    print('mean sd interaction_fraction cantelli')
    print(*(f'{float(z):.10e}' for z in [mean/DEN,sqrt(variance)/DEN,
                                        interaction/variance if variance else 0,risk]))


if __name__=='__main__':
    main()
