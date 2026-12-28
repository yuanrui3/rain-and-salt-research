"""Apply a single one-step relinking to the entire synthetic contact record."""
from registration_radius import HERE,sha256,c,np,matrices,gap,limited,EPS,Fraction
from registration import groups

PLAN='6cf18c5214c02534e25c4299892600e43f34e63be40d791ad1d979970872d008'
TIMES=(3,7,8)

def prepare(table):
    inputs={t:c.matched(t) for t in c.TIMES}
    bins=groups(np.concatenate([s for s,_ in inputs.values()]))
    costs={}
    for t,(states,target) in inputs.items():
        local,data=matrices(states,target,table)
        entries=gap(data['table'],data['neural'],1)
        subset=[]
        for g in bins:
            i=next(j for j,h in enumerate(local) if g[0] in h)
            ids=[local[i].index(k) for k in g]
            a,u=entries[i]
            subset.append((a[np.ix_(ids,ids)],u))
        costs[t]=subset
    return bins,costs

def combine(costs,times):
    for parts in zip(*(costs[t] for t in times),strict=True):
        scale=max(u for a,u in parts)
        yield sum(a*(scale//u) for a,u in parts),scale*len(times)

def evaluate(bins,costs,ids):
    return -sum(Fraction(sum(a[j,g.index(ids[i])] for j,i in enumerate(g)),221*u)
                for g,(a,u) in zip(bins,costs,strict=True))

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'RegistrationTracePlan.md').read_bytes()).hexdigest()==PLAN
    bins,costs=prepare(c.trial.fit(*c.trial.training()))
    print('target moved wins',*c.TIMES,'order')
    for name in (*TIMES,'mean'):
        times=TIMES if name=='mean' else (name,)
        value,ids=limited(bins,list(combine(costs,times)),1)
        result={t:evaluate(bins,v,ids) for t,v in costs.items()}
        assert value==sum(result[t] for t in times)/len(times)
        print(name,np.count_nonzero(ids!=np.arange(221)),sum(result[t]>EPS for t in TIMES),
              *(f'{float(v):.14e}' for v in result.values()),','.join(map(str,ids)))
