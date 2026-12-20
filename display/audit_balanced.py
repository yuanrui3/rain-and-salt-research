"""Independent vector shading, direct absolute errors and assignment audit."""
import numpy as np
from pathlib import Path
import sys
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'chronology'))
from predict import study,forecast
trial = study.base.trial
tol = 1e-10


def field(mat):
    angles = [(i,0) for i in (-65,-43,-27,-8,15,25,37,50)]
    angles.extend([(18,90),(38,-90),(65,47),(43,160)])
    theta, phi = np.radians(angles).T
    x,y,z,r = np.moveaxis(mat,-1,0)[...,None]
    along = x*np.cos(phi)+y*np.sin(phi)
    def direction(a):
        return np.maximum(0,along*np.sin(a)+z*np.cos(a))
    half = direction(theta/2)
    image = direction(theta)*(.3+.5*np.exp(np.log(half)*(2-2*r*r)/(r*r)))
    return (image[:,1,0]-image[:,0,0])-(image[:,1,1]-image[:,0,1])


def cost(e):
    rows = np.ascontiguousarray(e.reshape(-1,e.shape[-1]).T)
    n = len(rows)
    out = np.zeros((35,n,n))
    for i,x in enumerate(rows):
        for j,y in enumerate(rows):
            if i!=j:
                out[:,i,j]=[abs(x*(64-k)+y*k).mean()/(n*64) for k in range(-1,34)]
    return out


def solve(cost):
    # Combine all weights and both signs of each bound in a single subset DP.
    n = cost.shape[-1]
    vals = {0:0.}
    for row in range(n):
        nextvals = {}
        for mask,x in vals.items():
            for col in range(n):
                if mask & (1<<col) or col==row:
                    continue
                key = mask | (1<<col)
                nextvals[key] = np.minimum(nextvals.get(key,np.inf),x+cost[:,row,col])
        vals=nextvals
    return vals[(1<<n)-1]


def check(line, a, b):
    fields = line.split()
    d = (a-b)[1:-1]
    def lower(x,y):
        gap = (x-y)[1:-1]
        bend = (x[:-2]+x[2:])/2-x[1:-1]
        return min(solve(np.concatenate([e-s for e in (gap[:-1],gap[1:])
                                          for s in (bend[:-1],bend[1:])])))
    m = solve(d)
    M = -solve(-d)
    lo,hi = lower(a,b),-lower(b,a)
    np.testing.assert_allclose([m[0],min(m),max(M),lo,hi],
                               np.array(fields[4:9],float),atol=1e-12,rtol=0)
    assert abs(m[0])>tol
    sign = 1 if m[0]>0 else -1
    flips = np.where((m if sign>0 else -M)<-tol)[0]
    if len(flips):
        k = flips[0]
        assert fields[9:11]==['reversed',str(k)]
        # Choose the first prefix with a feasible suffix.
        from functools import lru_cache
        n = a.shape[-1]
        @lru_cache(None)
        def suffix(row,free):
            if row==n:
                return 0.,()
            return min(((sign*d[k,row,j]+suffix(row+1,free-{j})[0],j)
                        for j in free if j!=row),default=(np.inf,None))
        free, prefix, total = frozenset(range(n)), [], 0.
        for i in range(n):
            j=next(j for j in sorted(free) if j!=i and
                   total+sign*d[k,i,j]+suffix(i+1,free-{j})[0]<-tol)
            total+=sign*d[k,i,j]
            free=free-{j}
            prefix.append(j)
        assert fields[11]==','.join(map(str,prefix))
        assert abs(total*sign-float(fields[12]))<1e-12
    else:
        assert fields[9]==('robust' if lo>tol or hi<-tol else 'unresolved')


def run():
    states = study.base.inputs()
    table = trial.fit(*trial.training())
    rows = (here/'balanced.txt').read_text().splitlines()[1:]
    assert len(rows)==24
    visited = set()
    for step in (2,10):
        y=states[step]
        target=field(study.material(y,'reference'))
        scores={}
        for arm,z in dict(forecast(step,y),Replay=y).items():
            for mat,m in [('analytic',study.material(z,'reference')),
                          ('table',trial.table_surface(z,study.IDS,table)),
                          ('neural',study.material(z,'neural'))]:
                e=field(m)-target
                scores['plane',arm,mat]=cost(e[...,:8])
                scores['outside',arm,mat]=cost(e[...,8:])
        for line in rows:
            s,g,f,k=line.split()[:4]
            if int(s)!=step:
                continue
            a,b=([(g,'Combined',k),(g,'WeatherFlag',k)] if f=='forecast'
                 else [(g,k,'table'),(g,k,'neural')])
            check(line,scores[a],scores[b])
            visited.add((s,g,f,k))
    assert len(visited)==24
    print('PASS half angles, direct losses, subset extrema, continuous outer bounds and witnesses')


if __name__=='__main__':
    run()
