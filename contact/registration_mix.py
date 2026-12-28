"""Shared relinking under a predeclared weight sweep."""
from registration_trace import HERE,sha256,EPS,c,np,limited,prepare,evaluate,TIMES

PLAN='9dd01c639f614f6b560ff144b005725f249064d23c0177c8ce341d03be2d80bf'

def mix(costs,k):
    for (a,u),(b,v),(d,w) in zip(*(costs[t] for t in TIMES),strict=True):
        assert np.array_equal(b*w,d*v)
        yield (a*v*k+b*u*(100-k),100*u*v)

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'RegistrationMixPlan.md').read_bytes()).hexdigest()==PLAN
    bins,costs=prepare(c.trial.fit(*c.trial.training()))
    print('k optimum moved wins',*c.TIMES,'order')
    for k in range(1,100):
        value,ids=limited(bins,list(mix(costs,k)),1)
        result={t:evaluate(bins,v,ids) for t,v in costs.items()}
        assert value==(k*result[3]+(100-k)*result[7])/100
        wins=sum(result[t]>EPS for t in TIMES)
        print(k,f'{float(value):.14e}',np.count_nonzero(ids!=np.arange(221)),wins,
              *(f'{float(v):.14e}' for v in result.values()),','.join(map(str,ids)))
        if wins==3 or value<=EPS:
            break
