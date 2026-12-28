"""Intersection of gain-adjusted error intervals across all candidate panels."""
from itertools import permutations,combinations
from math import tanh,log
import numpy as np
from ring_order import panels,ROOT,EPS
from ring_sites import threshold


def cycles(y):
    n = len(y)
    costs = np.log(y)
    edges = np.max(costs[:,None,:]-costs[None,:,:],axis=2)
    for size in range(1,n+1):
        for nodes in combinations(range(n),size):
            for tail in permutations(nodes[1:]):
                c = (nodes[0],)+tail
                total = sum(edges[a,b] for a,b in zip(c,c[1:]+c[:1]))
                yield c,tanh(total/(2*size))


def gain_check(y,e):
    # Raise candidate gains until every candidate interval covers the
    # largest lower endpoint. A simple path uses at most n-1 edges.
    g = np.ones(len(y))
    for _ in range(len(y)-1):
        lower = np.max(y*g[:,None]*(1-e),axis=0)
        g = np.maximum(g,np.max(lower/(y*(1+e)),axis=1))
    scaled = g[:,None]*y
    reading = np.max(scaled*(1-e),axis=0)
    return float(np.max(abs(reading/scaled-1)))


def solve(y):
    assert y.ndim==2 and y.min()>0
    table = list(cycles(y))
    best = max(v for c,v in table)
    pair = max(v for c,v in table if len(c)<=2)
    winners = [c for c,v in table if abs(best-v)<=EPS]
    lo,hi = 0.,.9
    assert gain_check(y,hi)<=hi+EPS
    for _ in range(44):
        mid = (lo+hi)/2
        if gain_check(y,mid)<=mid+2e-14:
            hi = mid
        else:
            lo = mid
    assert abs(best-hi)<EPS and abs(gain_check(y,best)-best)<EPS
    scale = np.arange(1,len(y)+1)[:,None]**2
    assert abs(best-max(v for c,v in cycles(y*scale)))<EPS
    if len(y)==2:
        assert abs(best-threshold(*y))<EPS
    return best,pair,winners


def controls():
    a,b,_ = solve(np.array([[1.,1,1],[2,1,1],[2,2,1]]))
    assert abs(a-tanh(log(2)/3))<EPS
    assert abs(b-tanh(log(2)/4))<EPS and a>b
    assert solve(np.outer([1.,3,7],[2.,4,1]))[0]<EPS
    print('control %.12f %.12f'%(a,b))


def report():
    controls()
    data = panels()
    prior = (ROOT/'ring-order.txt').read_text().splitlines()
    for m in (4,5):
        limits = []
        pairs = []
        for h in ('AB','BA'):
            ids = [k for k in data if k.startswith(h)]
            assert len(ids)==6
            values = np.array([data[k][:,:m].ravel() for k in ids])
            excess = []
            for size in range(1,7):
                count = 0
                for subset in combinations(range(6),size):
                    joint,pair,winners = solve(values[list(subset)])
                    count += joint>pair+EPS
                excess.append(count)
            print(m,h,'excess',*excess)
            print(m,h,'joint %.12f pair %.12f delta %.12f at1'%(joint,pair,joint-pair),
                  joint<=.01,*('/'.join(ids[i] for i in c) for c in winners))
            limits.append(joint)
            pairs.append(pair)
        cross = min(threshold(a[:,:m],b[:,:m]) for i,a in data.items() if i.startswith('AB')
                    for j,b in data.items() if j.startswith('BA'))
        for rule,x in [('within',max(pairs)),('free-both',cross)]:
            saved, = [float(row.split()[3]) for row in prior if row.startswith(f'{m} {rule} ')]
            assert abs(x-saved)<EPS
        print(m,'interval %.12f %.12f nonempty'%(max(limits),cross),
              max(limits)<cross,'cross-at1',cross<=.01)


if __name__=='__main__':
    report()
