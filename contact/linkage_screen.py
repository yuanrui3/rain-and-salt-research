"""Necessary pre-contact diagnostic for a strict reversal."""
from linkage import HERE,sha256,c,np,Fraction as Q,EPS,prepare,evaluate,limited
from registration_rank import matrices

PLAN='4be85bd8a0f7149ac6bc89dd33a9eb5222a1da6f00f32d54ae9e2b33ac66d76f'

def baseline(bins,table):
    groups,data=matrices(*c.matched(2),table)
    out=[]
    for g in bins:
        k=next(i for i,h in enumerate(groups) if g[0] in h)
        idx=[groups[k].index(j) for j in g]
        a,u=data['table'][k]
        b,v=data['neural'][k]
        matrix=a[:,:,1]*v+b[:,:,1]*u
        out.append((matrix[np.ix_(idx,idx)],u*v))
    return out

def screen(bins,terms,base,callback=None):
    zero=[]
    ratios=[(Q(0),0,0)]
    failures=0
    for g,(a,u),(b,v) in zip(bins,terms,base,strict=True):
        assert not b.diagonal().any()
        high=2*len(g)*max(map(abs,a.flat))+1
        zero.append((np.where(b==0,a,high),u))
        for i,s in enumerate(g):
            for j,t in enumerate(g):
                if np.abs(c.f.XY[s]-c.f.XY[t]).sum()>1:
                    continue
                gain=Q(a[j,j]-a[i,j],u)
                cost=Q(b[i,j],v)
                if gain>0:
                    if cost==0:
                        failures+=1
                    else:
                        ratios.append((gain/cost,s,t))
    ratio,s,t=max(ratios,key=lambda z:(z[0],-z[1],-z[2]))
    initial=evaluate(bins,terms,list(range(221)))
    lower=(EPS-initial)/ratio if ratio and failures==0 else None
    value,ids=limited(bins,zero,1,callback)
    assert evaluate(bins,base,ids)==0 and evaluate(bins,terms,ids)==value
    return failures,ratio,s,t,lower,initial,value

def fmt(v):
    return '-' if v is None else f'{float(v):.14e}'

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'LinkageScreenPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    bins,costs=prepare(table)
    base=baseline(bins,table)
    ids=list(map(int,(HERE/'linkage-swap.txt').read_text().splitlines()[-1].split()[-1].split(',')))
    witness=-evaluate(bins,base,ids)
    bounds=[]
    print('s failures ratio omitted stamped necessary registered zero_optimum diagnostic44')
    for time in (3,7,8):
        bad,k,s,t,lower,initial,value=screen(bins,costs[time],base)
        bounds.append(lower)
        print(time,bad,fmt(k),s,t,*map(fmt,[lower,initial,value,witness]))
    print('joint',fmt(max((x for x in bounds if x is not None),default=None)))
