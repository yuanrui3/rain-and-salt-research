"""Joint count bounds under exactly three changed storms."""
from weather_join_links import (HERE,sha256,data,FIELDS,METHODS,integers,edges,np,Q,
                                bracket,improve,linear,moved,score,encode,combinations)
from weather_join_exceptions import active

PLAN='cb4c2829b7045481c04de4af007b18bf482638bf97efefdbfa5b458a4638eeb0'

def restrict(z,group):
    costs=z[list(group)].copy()
    original=sum(t.trace() for t in z)
    costs[0,0,:]+=original-sum(t.trace() for t in costs)
    assert sum(t.trace() for t in costs)==original
    return costs

def triples(z):
    p=linear(z)[0]
    gains=[t.trace()-t[range(16),order].sum() for t,order in zip(z,p)]
    baseline=sum(t.trace() for t in z)
    for group in combinations(active(z),3):
        if sum(gains[i] for i in group)<=baseline:
            continue
        costs=restrict(z,group)
        _,price,bound,low,opt,win=bracket(costs)
        best=improve(costs,win) if low<moved(win) else win
        assert score(costs,best)<0
        yield group,low,moved(best),price,bound,opt,best

def main():
    assert __debug__ and sha256((HERE/'WeatherJoinBudgetPlan.md').read_bytes()).hexdigest()==PLAN
    predictions=data()
    records={k:integers([edges(predictions[m][0][...,s]) for m in METHODS]) for k,s in FIELDS.items()}
    unit,(a,b,_)=records['normal']
    all_rows=list(triples(b-a))
    print('triple low high price intercept optimizer witness')
    for g,lower,upper,p,v,opt,win in all_rows:
        print(','.join(map(str,g)),lower,upper,p/unit,v/unit,encode(opt),encode(win))
    group,_,up,_,_,_,orders=min(all_rows,key=lambda row:row[2])
    full=[list(range(16)) for _ in range(164)]
    for i,p in zip(group,orders):
        full[i]=p
    print('summary',len(all_rows),min(r[1] for r in all_rows),up,','.join(map(str,group)))
    for field,(scale,(x,y,_)) in records.items():
        main,both=[float(Q(score(m,full),164*16*scale))**.5 for m in (x,y)]
        print(field,*(f'{v:.14e}' for v in (main,both,100*(both/main-1))))

if __name__=='__main__':
    main()
