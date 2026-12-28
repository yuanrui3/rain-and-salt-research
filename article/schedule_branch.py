from schedule_reversal import HERE,cases,np,sha256,F

PLAN='c45f8a04f509b25cd0e3b84feedf229fe3b1ecb16cfcbaeb6f5959ba0d6dd6cc'

def search(z,unit,omit,visit=None):
    n=len(z)-1
    delta=z[:,1]-z[:,0]
    change=delta[:,1::2].sum(axis=1)
    order=sorted([i for i in range(len(z)) if i!=omit and any(delta[i])],
                 key=lambda i:(-abs(change[i]),i))
    masks=np.array([[(k>>j)&1 for j in range(6)] for k in range(1,64)],dtype=object)
    weighted=(z@masks.T)*10**9
    bound=weighted[:,0].sum(axis=0)-weighted[omit,0]+n*unit*masks.sum(axis=1)
    increments={}
    for i in order:
        low=weighted[i].min(axis=0)
        bound+=low-weighted[i,0]
        increments[i]=weighted[i]-low
    nodes=cuts=0
    def walk(t,b,path):
        nonlocal nodes,cuts
        if nodes==200000:
            return 'open'
        nodes+=1
        for j,v in enumerate(b):
            if v>=0:
                if visit is not None:
                    visit(order,path,j+1)
                cuts+=1
                return None
        if t==len(order):
            return path
        i=order[t]
        first=int(change[i]<0)
        for choice in (first,1-first):
            result=walk(t+1,b+increments[i][choice],path+(choice,))
            if result is not None:
                return result
        return None
    result=walk(0,bound,())
    if result is None or result=='open':
        return ['excluded' if result is None else 'open',nodes,cuts,len(order)]
    late=sorted(i for i,c in zip(order,result) if c)
    vals=sum(z[i,int(i in late)] for i in range(len(z)) if i!=omit)
    assert max(vals)*10**9 < -n*unit
    return ['win',nodes,cuts,len(order),','.join(map(str,late)) or '-',
            *(f'{float(F(v,n*unit)):.12e}' for v in vals)]

def inputs():
    rows=list(cases())[1:4]
    unit=max(r[-1] for r in rows)
    return np.concatenate([v[:,:,2:]*(unit//s) for name,_,_,v,s in rows],axis=2),unit

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleBranchPlan.md').read_bytes()).hexdigest()==PLAN
    x,unit=inputs()
    print('omit status nodes pruned active late gaps')
    for line in (HERE/'schedule-resolve.txt').read_text().splitlines():
        if ' open ' in line:
            omit=int(line.split()[0])
            print(omit,*search(x,unit,omit),flush=True)
