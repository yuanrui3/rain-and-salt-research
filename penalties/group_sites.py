"""Count sign changes over every deterministic omission rule on weather strata."""
from itertools import product
from bisect import bisect_left,bisect_right
from math import sqrt,fsum
import numpy as np
from storm_sites import PANEL


def categories(events):
    assert np.array_equal(events[::2],events[1::2][:,[0,2,1,3,4]])
    rows=events[::2]
    assert np.all(rows[:,1,8]>0) and np.all(rows[:,2,8]==0)
    selected=rows[np.isin(rows[:,3,2],np.arange(24,57,8)*60)]
    assert len(selected)==164
    minutes=selected[:,3,2]/60
    cold=selected[:,1,3]<0
    joint=[(int(t),int(c)) for t,c in zip(minutes,cold)]
    groups=[]
    for keys in ([k[0] for k in joint],[k[1] for k in joint],joint):
        groups.append([[i for i,a in enumerate(keys) if a==k] for k in sorted(set(keys))])
    assert list(map(len,groups))==[5,2,10]
    folds=np.zeros(4,int)
    for g in groups[-1]:
        assert len(g)>=4
        folds+=np.bincount(np.arange(len(g))%4)
    assert list(folds)==[45,42,39,38]
    return groups


def counts(rows):
    def sums(part):
        return sorted(map(sum,product(*part)))
    mid=len(rows)//2
    right=sums(rows[mid:])
    neg=tie=0
    for a in sums(rows[:mid]):
        k=bisect_left(right,-a)
        neg+=k
        tie+=bisect_right(right,-a)-k
    return neg,tie,6**len(rows)-neg-tie


def scores(x,y,groups):
    scale=max(float(v).as_integer_ratio()[1] for m in (x,y) for v in m[:,PANEL].flat)
    def integer(v):
        a,b=float(v).as_integer_ratio()
        return a*(scale//b)
    rows=[]
    for group in groups:
        terms=[sum(integer(y[i,j])-integer(x[i,j]) for i in group) for j in PANEL]
        rows.append([sum(terms)-v for v in terms])
    def witness(choose):
        omit=[PANEL[r.index(choose(r))] for r in rows]
        a,b=[sqrt(fsum(m[i,j] for g,k in zip(groups,omit) for i in g for j in PANEL if j!=k)/820)
             for m in (x,y)]
        return sum(map(choose,rows))/(820*scale),b-a,omit
    return counts(rows),witness(min),witness(max)
