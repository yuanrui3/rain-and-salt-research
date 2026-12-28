"""Exact pooled comparison over deterministic adjacent half tables."""
from collections import Counter
from hashlib import sha256
from itertools import product
from fractions import Fraction as F
import numpy as np
from drift_order_pairs import HERE, get_fields
from drift_order_keys import lookup, weights

PLAN = '23e46739320fa3dacf780a4712e94e66ac5cc79ac88674c79af6a185afe19c1c'
SCALE = 2**24


def enclose(x):
    mid = np.float16(x)
    down = np.nextafter(mid,np.float16(-np.inf)) if float(mid)>x else mid
    up = np.nextafter(mid,np.float16(np.inf)) if float(mid)<x else mid
    assert np.isfinite([down,mid,up]).all() and float(down)<=x<=float(up)
    return tuple(int(float(y)*SCALE) for y in (down,mid,up))


def model(fields,arms):
    table = lookup(arms,fields)
    keys = sorted(table)
    index = {k:i for i,k in enumerate(keys)}
    rows = [(s,tuple(index[k] for k in row))
            for arm,s in zip(arms,(-1,1),strict=True) for row in arm]
    g = Counter()
    for s,row in rows:
        w = weights(row)
        for i,a in w.items():
            for j,b in w.items():
                if i<=j:
                    g[i,j] += s*a*b*(1 if i==j else 2)
    return [table[k] for k in keys],rows,{ij:n for ij,n in g.items() if n}


def direct(rows,y):
    return sum(s*((y[c]-y[d])-(y[a]-y[b]))**2 for s,(a,b,c,d) in rows)


def optimize(g,limits,sense):
    # Each factor maps ordered binary choices to an integer cost.
    factors = []
    for (i,j),v in g.items():
        scope = tuple(k for k in sorted({i,j}) if limits[k][0]!=limits[k][-1])
        def cost(bits):
            state = dict(zip(scope,bits,strict=True))
            return sense*v*limits[i][2*state.get(i,0)]*limits[j][2*state.get(j,0)]
        factors.append((scope,{x:cost(x) for x in product((0,1),repeat=len(scope))}))
    edges = sum(len(scope)==2 for scope,_ in factors)
    live = set().union(*(set(scope) for scope,_ in factors))
    trace = []
    width = 0
    while live:
        adj = {i:set() for i in live}
        for scope,_ in factors:
            for i in scope:
                adj[i].update(scope)
        i = min(live,key=lambda t:(len(adj[t]),t))
        live.remove(i)
        rest = tuple(sorted(adj[i]-{i}))
        width = max(width,len(rest))
        if width>16:
            raise RuntimeError(f'elimination width {width} exceeds 16')
        group = [(scope,cost) for scope,cost in factors if i in scope]
        factors = [(scope,cost) for scope,cost in factors if i not in scope]
        arg,values = {},{}
        for bits in product((0,1),repeat=len(rest)):
            state = dict(zip(rest,bits,strict=True))
            choices = []
            for state[i] in (0,1):
                choices.append(sum(cost[tuple(state[j] for j in scope)] for scope,cost in group))
            arg[bits] = int(choices[1]<choices[0])
            values[bits] = min(choices)
        factors.append((rest,values))
        trace.append((i,rest,arg))
    state = {}
    for i,rest,arg in reversed(trace):
        state[i] = arg[tuple(state[j] for j in rest)]
    return sense*sum(cost[()] for _,cost in factors),[x[2*state.get(i,0)] for i,x in enumerate(limits)],width,edges


def evaluate(table,rows,g,site,channels):
    totals = [0]*5
    free,width,edges = 0,0,0
    for c in channels:
        limits = [enclose(float(x[site,c])) for x in table]
        free += sum(a!=b for a,_,b in limits)
        for s,j in [(1,0),(-1,4)]:
            value,y,w,e = optimize(g,limits,s)
            assert value==direct(rows,y)
            totals[j] += value
            width = max(width,w)
            if s==1:
                edges += e
        for j in range(3):
            totals[j+1] += direct(rows,[x[j] for x in limits])
    assert all(totals[0]<=x<=totals[-1] for x in totals)
    return totals,free,width,edges


def main():
    assert __debug__ and sha256((HERE/'DriftOrderRoundPlan.md').read_bytes()).hexdigest()==PLAN
    fields,_,arms = get_fields(True)
    table,rows,g = model(fields,arms)
    den = 164*16*SCALE**2
    print('keys',len(table),'denominator',den)
    print('group min down nearest up max positive negative mixed endpoint free width edges')
    for name,channels in [('rough',(3,)),('normal',(0,1,2))]:
        cases = [evaluate(table,rows,g,j,channels) for j in range(16)]
        totals = [sum(col) for col in zip(*(v for v,*_ in cases),strict=True)]
        counts = Counter('positive' if v[0]>0 else 'negative' if v[-1]<0 else
                         'mixed' if v[0]<0<v[-1] else 'endpoint' for v,*_ in cases)
        print(name,*totals,*(counts[k] for k in ('positive','negative','mixed','endpoint')),
              sum(x[1] for x in cases),max(x[2] for x in cases),sum(x[3] for x in cases))


if __name__=='__main__':
    main()
