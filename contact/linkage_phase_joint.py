"""One wrong assignment for multiple distinct states and materials."""
from math import gcd
from linkage_phase import HERE,sha256,c,np,prepare_phase,evaluate,EPS,solve,fmt,PHASES

PLAN='443afb60c25c84ea4dca93d3f14df9e44ac532e729b6e90c37153dd59548a8de'
PAIRS=[(p,t) for p in PHASES for t in (3,7)]

def combine(terms,weights):
    for group in zip(*terms,strict=True):
        unit=max(s for a,s in group)
        yield sum(a*(unit//s)*w for (a,s),w in zip(group,weights,strict=True)),unit*sum(weights)

def compositions(n,length):
    if length==1:
        yield (n,)
    else:
        for first in range(n+1):
            for tail in compositions(n-first,length-1):
                yield (first,)+tail

def weights(length):
    for n in range(1,13):
        for w in compositions(n,length):
            if gcd(*w)==1:
                yield w

def search(bins,terms,allowed):
    for i,w in enumerate(weights(len(terms)),1):
        value,ids=solve(bins,list(combine(terms,w)),allowed)
        scores=[evaluate(bins,t,ids) for t in terms]
        assert sum(z*k for z,k in zip(scores,w))==sum(w)*value
        if value<=EPS or min(scores)>EPS:
            return ('excluded' if value<=EPS else 'win'),i,w,value,ids
    return 'open',i,w,value,ids

def main():
    assert __debug__ and sha256((HERE/'LinkagePhaseJointPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    data={p:prepare_phase(p,table) for p in PHASES}
    _,bins,allowed,_,_=data[100]
    for _,groups,mask,_,cost in data.values():
        assert groups==bins and np.array_equal(mask,allowed)
        assert all(np.array_equal(a*v,b*u) for (a,u),(b,v) in zip(cost[7],cost[8],strict=True))
    terms=[data[p][-1][t] for p,t in PAIRS]
    print('phases status attempts weights optimum p100_3 p100_7 p101_3 p101_7 p102_3 p102_7 p103_3 p103_7 order')
    for name,part in [('101',terms[2:4]),('100+101',terms[:4])]:
        result,i,w,val,ids=search(bins,part,allowed)
        print(name,result,i,','.join(map(str,w)),fmt(val),
              *(fmt(evaluate(bins,t,ids)) for t in terms),','.join(map(str,ids)))

if __name__=='__main__':
    main()
