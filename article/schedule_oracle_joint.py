"""Hindsight schedule policies with both shading responses scored together."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import numpy as np
from schedule_oracle import HERE,FITS,collect,replay

PLAN = '587293c25a067c95797e6978425daac2684151da2ac8c4e246f97c16f3c01790'


def keys():
    obs = replay.study.obs
    events = obs.pond.generate('train')[1]
    mask = np.isin(events[:,3,2],np.array(obs.PRIMARY)*60)
    assert np.array_equal(mask[::2],mask[1::2])
    return [(int(e[3,2]),bool(e[1,3]<0)) for e in events[mask][::2]]


def grouped(d,den,keys):
    groups = sorted(set(keys))
    parts = np.array([d[[t for t,key in enumerate(keys) if key==g]].sum(axis=0) for g in groups])
    choices = np.array(list(product(range(2),repeat=len(groups))))
    raw = parts[np.arange(len(groups)),choices].sum(axis=1)/len(keys)
    objective = (raw/den).max(axis=1)
    j = objective.argmin()
    return choices[j],raw[j],objective[j],int((raw < -1e-9).all(axis=1).sum())


def separate(d,den):
    # Exact rational arithmetic on the input binary64 gaps and channel means.
    q = [[[F(float(z))/F(float(u)) for z,u in zip(row,den)] for row in pair] for pair in d]
    n = len(q)
    weights = {F(0),F(1)}
    for (a,b),(c,e) in q:
        slope = (a-b)-(c-e)
        if slope and 0<(p:=(e-b)/slope)<1:
            weights.add(p)

    def eval_at(w):
        values = [tuple(w*a+(1-w)*b for a,b in pair) for pair in q]
        return sum(map(min,values))/n,values

    lower,w = max((eval_at(w)[0],w) for w in weights)
    values = eval_at(w)[1]
    policy = [int(a>b) for a,b in values]
    ties = [i for i,(a,b) in enumerate(values) if a==b and q[i][0]!=q[i][1]]
    assert len(ties)<=1
    if ties:
        def cost(v):
            policy[ties[0]] = v
            return max(map(sum,zip(*(pair[j] for pair,j in zip(q,policy)))))
        first,second = cost(0),cost(1)
        policy[ties[0]] = int(second<first)
    return float(lower),np.array(policy)


def main():
    assert __debug__ and sha256((HERE/'ScheduleJointPlan.md').read_bytes()).hexdigest()==PLAN
    data = collect()
    groups = keys()
    base = data['coarse'][2:]
    assert np.array_equal(base[:,:,0],base[:,:,1])
    den = base[:,:,0].mean(axis=1)
    assert np.min(den)>0
    print('fit rule rough normal max_relative count_or_lower late')
    for arm in FITS:
        d = (data[arm][2:]-base).transpose(1,2,0)
        for name,labels in [('duration',[t for t,c in groups]),('strata',groups)]:
            policy,raw,obj,count = grouped(d,den,labels)
            print(arm,name,*(f'{x:.14e}' for x in (*raw,obj)),count,''.join(map(str,policy)))
        bound,policy = separate(d,den)
        for name,j in [('pair',policy),('rough',d[:,:,0].argmin(axis=1)),('normal',d[:,:,1].argmin(axis=1))]:
            raw = d[np.arange(len(j)),j].mean(axis=0)
            score = max(raw/den)
            assert score>=bound-1e-12
            print(arm,name,*(f'{x:.14e}' for x in (*raw,score,bound)),
                  ','.join(map(str,np.flatnonzero(j))) or '-')


if __name__=='__main__':
    main()
