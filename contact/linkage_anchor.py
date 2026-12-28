"""A pre-stamp signed residual correction, including dry controls."""
from registration_trace import HERE,sha256,c,np,limited,evaluate
from registration_rank import gap
from registration import groups

PLAN='1d576d4899eae0f7b3b5411ada4d4ffb1d48e11894d601a25049c68e03640a81'

def setup():
    data={t:c.matched(t) for t in c.TIMES}
    bins=groups(np.concatenate([state for state,_ in data.values()]))
    witness=list(map(int,(HERE/'linkage-swap.txt').read_text().splitlines()[-1].split()[-1].split(',')))
    return data,bins,witness

def build(data,bins,table,t,method):
    def residual(time):
        state,target=data[time]
        return c.render(state,method,table)-target
    base=residual(2)
    assert np.array_equal(base[0],base[1])
    adjusted=residual(t)-base
    out=[]
    for g in bins:
        costs=c.distances(adjusted[1,g][None,:,:]-adjusted[0,g][:,None,:])
        u=max(float(v).as_integer_ratio()[1] for v in costs.flat)
        out.append((np.array([int(float(v)*u) for v in costs.flat],object).reshape(costs.shape),u))
    return out

def fmt(v):
    return f'{float(v):.14e}'

def main():
    assert __debug__ and sha256((HERE/'LinkageAnchorPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    data,bins,ids=setup()
    print('time method channel registered adjusted44 min max')
    for t in c.TIMES:
        values={}
        for name in c.METHODS:
            values[name]=build(data,bins,table,t,name)
            for j,label in enumerate('RN'):
                costs=[(a[:,:,j],u) for a,u in values[name]]
                before=-evaluate(bins,costs,np.arange(221))
                witness=-evaluate(bins,costs,ids)
                low=-limited(bins,costs,1)[0]
                high=limited(bins,[(-a,u) for a,u in costs],1)[0]
                assert low<=before<=high and low<=witness<=high
                print(t,name,label,*map(fmt,[before,witness,low,high]))
        matrix=gap(values['table'],values['neural'],1)
        peak,order=limited(bins,matrix,1)
        print(t,'gap',fmt(peak),','.join(map(str,order)))

if __name__=='__main__':
    main()
