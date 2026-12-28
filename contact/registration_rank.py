"""Optimize the gap using a single stamped row assignment for both methods."""
from registration import HERE,sha256,c,np,assign,groups,combinations,Fraction

PLAN='cab93f6788f508d17aab76ddc1fb4f9a8170ffd828b9866dfd351c3dcb27b2e1'
EPS=Fraction(1,10**12)

def matrices(states,target,table):
    sets=groups(states)
    result={}
    for name in c.METHODS:
        residual=c.render(states,name,table)-target
        result[name]=[]
        for g in sets:
            vals=c.distances(residual[1,g][None,:,:]-residual[0,g][:,None,:])
            scale=max(float(v).as_integer_ratio()[1] for v in vals.flat)
            data=np.array([int(float(v)*scale) for v in vals.flat],object).reshape(vals.shape)
            result[name].append((data,scale))
    return sets,result

def gap(first,second,k):
    out=[]
    for (a,p),(b,q) in zip(first,second,strict=True):
        u=max(p,q)
        out.append((b[:,:,k]*(u//q)-a[:,:,k]*(u//p),u))
    return out

def solve(groups,costs,sign,verify=None):
    n=sum(map(len,groups))
    ids=list(range(n))
    value=Fraction(0)
    for g,(matrix,u) in zip(groups,costs,strict=True):
        a=(sign*matrix).tolist()
        perm,x,y=assign(a)
        if verify is not None:
            verify(a,perm,x,y)
        for i,j in enumerate(perm):
            ids[g[i]]=g[j]
        value-=Fraction(sum(x)+sum(y),u*n)
    return value,tuple(ids)

def main():
    assert __debug__ and sha256((HERE/'RegistrationRankPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    bank={}
    print('time channel first second registered maximum status permutation')
    for t in c.TIMES:
        groups,values=matrices(*c.matched(t),table)
        for k,channel in enumerate('RN'):
            for a,b in combinations(c.METHODS,2):
                costs=gap(values[a],values[b],k)
                before=-sum(Fraction(v.trace(),s*221) for v,s in costs)
                tie=abs(before)<=EPS
                sign=-1 if before>EPS else 1
                value,ids=solve(groups,costs,sign)
                if tie:
                    alt,other=solve(groups,costs,-1)
                    if alt>value:
                        value,ids,sign=alt,other,-1
                if sign<0:
                    a,b=b,a
                code=bank.setdefault(ids,len(bank))
                status=('split' if value>EPS else 'tie') if tie else ('reverse' if value>EPS else 'stable')
                print(t,channel,a,b,f'{float(sign*before):.14e}',f'{float(value):.14e}',status,code)
    for ids,i in bank.items():
        print('order',i,','.join(map(str,ids)))

if __name__=='__main__':
    main()
