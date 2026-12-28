"""Within-depth assignment bounds on registered synthetic contact residuals."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import numpy as np
import compare as c

HERE=Path(__file__).resolve().parent
PLAN='8ec4258d95fe5c1f234757eabb746a0d32ae77c1ac6e1c301c5b7f9442973815'

def align(ids,records,n):
    if len(ids)!=n or len(records)!=n or set(ids)!=set(range(n)):
        raise ValueError('Expected each original site exactly once')
    return records[np.argsort(ids)]

def assign(a):
    """Integer minimum matching with row and column potentials."""
    n=len(a)
    if all(row==a[0] for row in a):
        return list(range(n)),[0]*n,a[0][:]
    if all(min(row)==max(row) for row in a):
        return list(range(n)),[row[0] for row in a],[0]*n
    u,v=[0]*(n+1),[0]*(n+1)
    p=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i
        used=[False]*(n+1)
        prev=[0]*(n+1)
        slack=[None]*(n+1)
        j=0
        while p[j]:
            used[j]=True
            r=p[j]
            delta=None
            for k in range(1,n+1):
                if used[k]:
                    continue
                cost=a[r-1][k-1]-u[r]-v[k]
                if slack[k] is None or cost<slack[k]:
                    slack[k],prev[k]=cost,j
                if delta is None or slack[k]<delta:
                    delta,h=slack[k],k
            for k in range(n+1):
                if used[k]:
                    u[p[k]]+=delta
                    v[k]-=delta
                else:
                    slack[k]-=delta
            j=h
        while j:
            p[j]=p[prev[j]]
            j=prev[j]
    perm=[0]*n
    for j in range(1,n+1):
        perm[p[j]-1]=j-1
    return perm,u[1:],v[1:]

def bounds(x,verify=None):
    scale=max(float(v).as_integer_ratio()[1] for v in x.flat)
    out=[]
    for sign in (1,-1):
        a=[[sign*int(float(v)*scale) for v in row] for row in x]
        perm,u,v=assign(a)
        if verify:
            verify(x,scale,sign,perm,u,v)
        out.append(Fraction(sign*sum(row[j] for row,j in zip(a,perm)),scale))
    return out

def groups(states):
    bins={}
    for i,key in enumerate(states.T):
        bins.setdefault(tuple(key),[]).append(i)
    return list(bins.values())

def score(states,pred,target,verify=None):
    n=states.shape[1]
    ids=np.arange(n)
    totals=[[Fraction(0),Fraction(0)] for _ in range(2)]
    residual=pred-target
    for group in groups(states):
        ids[group]=group[1:]+group[:1]
        costs=c.distances(residual[1,None,group,:].reshape(1,-1,4)-residual[0,group,:][:,None,:])
        for k in (0,1):
            low,high=bounds(costs[:,:,k],verify)
            totals[k][0]+=low
            totals[k][1]+=high
    np.testing.assert_array_equal(states[:,ids],states)
    for a in (pred,target):
        np.testing.assert_array_equal(align(ids,a[1,ids],n),a[1])
    before=c.distances(residual[1]-residual[0]).mean(0)
    after=c.distances(residual[1,ids]-residual[0]).mean(0)
    c.close(c.distances(residual[1,ids]).mean(0),c.distances(residual[1]).mean(0))
    return [*before,*after,*(float(t/n) for pair in totals for t in pair)]

def main():
    assert __debug__ and sha256((HERE/'RegistrationPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    print('s method R N cycleR cycleN minR maxR minN maxN')
    for t in c.TIMES:
        states,target=c.matched(t)
        values={}
        for name in c.METHODS:
            row=score(states,c.render(states,name,table),target)
            print(t,name,*(f'{v:.14e}' for v in row))
            values[name]=row
        for j,label in enumerate('RN'):
            for a,b in combinations(c.METHODS,2):
                before=values[a][j]-values[b][j]
                after=values[a][j+2]-values[b][j+2]
                if min(abs(before),abs(after))>c.EPS and before*after<0:
                    print('reverse',t,label,a,b)

if __name__=='__main__':
    main()
