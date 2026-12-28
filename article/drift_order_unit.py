"""Uniform bounds for normalized, componentwise half storage."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import isqrt
import numpy as np
from drift_order_round import enclose, direct, get_fields, model, SCALE, HERE
from drift_order_cut import curve

PLAN = '90b47ce422401cf0d58f9c671e39c5b44dd0bd46a65b8b4a6dc0bbd6fb6e1792'
U = 1<<48
DEN = U*U*164*16
ERROR = 129*U*164*16


def unit(y):
    n = sum(x*x for x in y)
    if not n:
        raise ValueError('zero normal')
    def floor(x):
        v = x*x*U*U
        k = isqrt(v//n)
        return k if x>=0 else -k-int(k*k*n!=v)
    return tuple(map(floor,y))


def dots(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def replay(rows,y):
    return sum(direct(rows,col) for col in zip(*y,strict=True))


def solve(options,g,op):
    factors = []
    for (i,j),v in g.items():
        x = np.array(options[i],dtype=object)
        y = np.array(options[j],dtype=object)
        if i==j:
            factors.append(((i,),v*(x*x).sum(axis=1)))
        else:
            factors.append(((i,j),v*(x@y.T)))
    trace = []
    width = 0
    while any(scope for scope,_ in factors):
        adj = defaultdict(set)
        for scope,_ in factors:
            for i in scope:
                adj[i].update(scope)
        i = min(adj,key=lambda j:(len(adj[j]),j))
        block = tuple(sorted(adj[i]))
        width = max(width,len(block)-1)
        if width>4:
            raise ValueError('width exceeds four')
        total = sum(v.reshape(tuple(len(options[j]) if j in scope else 1 for j in block))
                    for scope,v in factors if i in scope)
        axis = block.index(i)
        rest = tuple(t for t in block if t!=i)
        best = np.argmin if op==min else np.argmax
        trace.append((i,rest,np.asarray(best(total,axis=axis))))
        factors = [(s,v) for s,v in factors if i not in s]
        factors.append((rest,total.min(axis=axis) if op==min else total.max(axis=axis)))
    state = [0]*len(options)
    for i,rest,arg in reversed(trace):
        state[i] = int(arg[tuple(state[t] for t in rest)])
    return sum(v for _,v in factors),[v[t] for v,t in zip(options,state,strict=True)],width


def sweep(values,limits,g):
    changes = defaultdict(list)
    current = [[b for a,m,b in row] for row in limits]
    for i,row in enumerate(limits):
        for j,(a,m,b) in enumerate(row):
            if a!=b:
                changes[(F(values[i][j])*SCALE-a)/(b-a)].append((i,j,a))
    y = list(map(unit,current))
    adj = defaultdict(list)
    events = Counter({F(0):0})
    for (i,j),v in g.items():
        events[0] += v*dots(y[i],y[j])
        adj[i].append((j,v))
        if i!=j:
            adj[j].append((i,v))
    for t in sorted(changes):
        for i,c,a in changes[t]:
            current[i][c] = a
            z = unit(current[i])
            events[t] += sum(v*(dots(z,z if i==j else y[j])-dots(y[i],y[j]))
                             for j,v in adj[i])
            y[i] = z
    return events


def site(values,rows,g):
    limits = [[enclose(x) for x in v] for v in values]
    opts = [[unit(t) for t in product(*(sorted({a,b}) for a,m,b in row))] for row in limits]
    totals = []
    for op in (min,max):
        cost,y,width = solve(opts,g,op)
        assert cost==replay(rows,y)
        totals.append(cost)
    for c in range(3):
        totals.append(replay(rows,[unit(tuple(t[c] for t in row)) for row in limits]))
    events = sweep(values,limits,g)
    assert events[0]==totals[4] and sum(events.values())==totals[2]
    return totals,events,width


def main():
    assert __debug__ and sha256((HERE/'DriftOrderUnitPlan.md').read_bytes()).hexdigest()==PLAN
    fields,_,arms = get_fields(True)
    table,rows,g = model(fields,arms)
    cases = [site([tuple(map(float,t[j,:3])) for t in table],rows,g) for j in range(16)]
    totals = [sum(col) for col in zip(*(c for c,e,w in cases),strict=True)]
    events = Counter()
    counts = Counter()
    for (low,high,*_),changes,_ in cases:
        events.update(changes)
        counts['positive' if low>ERROR//16 else 'negative' if high< -ERROR//16
               else 'mixed' if low< -ERROR//16 and high>ERROR//16 else 'unknown'] += 1
    scores = list(curve(events).values())
    print('denominator',DEN,'error',ERROR,'width',max(w for c,e,w in cases))
    print('min max down nearest up')
    print(*totals)
    print('sites positive negative mixed unknown',*(counts[x] for x in ('positive','negative','mixed','unknown')))
    print('sweep',len(scores),min(scores),max(scores))
    print('positive negative unknown',sum(v>ERROR for v in scores),sum(v< -ERROR for v in scores),
          sum(abs(v)<=ERROR for v in scores))


if __name__=='__main__':
    main()
