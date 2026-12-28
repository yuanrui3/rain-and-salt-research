"""Exact restricted assignment with a strict slack budget."""
from itertools import product
from weather_join_budget import HERE,sha256,data,FIELDS,METHODS,integers,edges,Q,np,encode
from weather_join_links import paid,linear
PLAN='cf6909e7ca93d1d0fc6eca9a3718237afe58963868e083ae69baa6ace7a9fde4'
GROUP=[12,31,95]

def frontier(z,limit):
    options=[list(np.flatnonzero(row<limit).astype(int).tolist()) for row in z]
    states={(0,0):(0,())}
    sizes=[]
    rows=sorted(range(16),key=lambda i:(len(options[i]),i))
    for i in rows:
        new={}
        for (mask,k),(cost,seq) in states.items():
            for j in options[i]:
                value=cost+z[i,j]
                n=k+(i!=j)
                if mask>>j&1 or value>=limit or n>15:
                    continue
                key=mask|(1<<j),n
                if key not in new or value<new[key][0]:
                    new[key]=(value,seq+(j,))
                    if len(new)>500000:
                        raise RuntimeError('unresolved')
        states=new
        sizes.append(len(states))
    return sizes,{k:(v,[s[rows.index(i)] for i in range(16)]) for (_,k),(v,s) in states.items()}

def main():
    assert __debug__ and sha256((HERE/'WeatherJoinClosePlan.md').read_bytes()).hexdigest()==PLAN
    capture=data()
    unit,(a,b,_)=integers([edges(capture[m][0][...,:3]) for m in METHODS])
    full=b-a
    row=next(r.split() for r in (HERE/'weather-join-budget.txt').read_text().splitlines() if r.startswith('12,31,95 '))
    price,bound=map(Q,row[3:5])
    scale=unit*(price*unit).denominator
    paid_terms=paid(full[GROUP],price*unit)
    outside=sum(t.trace() for i,t in enumerate(full) if i not in GROUP)
    orders,_,cert=linear(paid_terms)
    assert (sum(sum(x)+sum(y) for _,x,y in cert)+outside*(scale//unit))==bound*scale
    budget=(15*price-bound)*scale
    assert budget.denominator==1 and budget>0
    tables=[]
    print('allowance',budget)
    for i,t,(_,x,y) in zip(GROUP,paid_terms,cert):
        slack=t-np.array(x,object)[:,None]-np.array(y,object)
        assert slack.min()>=0
        sizes,options=frontier(slack,budget.numerator)
        print(i,(slack<budget).sum(),','.join(map(str,sizes)),','.join(map(str,sorted(options))) or '-')
        tables.append(options)
    for ks in product(*tables):
        if sum(ks)==15 and sum(t[k][0] for k,t in zip(ks,tables))<budget:
            print('win',encode([t[k][1] for k,t in zip(ks,tables)]))
            return
    print('excluded')

if __name__=='__main__':
    main()
