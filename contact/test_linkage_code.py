"""Scalar linkage masks and signed endpoint replay with assignment certificates."""
from math import floor
from linkage_code import HERE,PLAN,sha256,c,np,prepare,geometry,outputs,accept,solve,move_terms,TIMES
from test_registration_radius import d

assert __debug__ and sha256((HERE/'LinkageCodePlan.md').read_bytes()).hexdigest()==PLAN
table=c.trial.fit(*c.trial.training())
bins,costs=prepare(table)
data=outputs(table)
raw={t:c.ref.oracle(t) for t in c.TIMES}
pred={(m,t):c.render(raw[t][0],m,table) for t in c.TIMES for m in ('table','neural')}
depth=np.concatenate([state for state,_ in raw.values()])
edges=[(i,j) for i in range(221) for j in range(221) if d(i,j)<=1 and np.array_equal(depth[:,i],depth[:,j])]
ids=list(map(int,(HERE/'linkage-swap.txt').read_text().splitlines()[-1].split()[-1].split(',')))

def scalar(x,b):
    return x if b=='exact' else floor((min(1.,max(-1.,x))+1)*((1<<b)-1)/2+.5)

def masks(method,b):
    allowed=np.zeros((221,221),bool)
    names=['neural','table'] if method=='both' else ([] if method=='none' else [method])
    for i,j in edges:
        allowed[i,j]=all(scalar(pred[m,2][0,i,k],b)==scalar(pred[m,2][1,j,k],b)
                         for m in names for k in (0,1))
    return allowed

def replay(t,order):
    def score(method):
        a=pred[method,t]
        target=raw[t][1]
        r=(a[1,order]-a[0])-(target[1,order]-target[0])
        return np.linalg.norm(r[:,:3],axis=1).mean()
    return score('table')-score('neural')

def prove(terms,allowed):
    def dual(g,matrix,perm,x,y,radius):
        a,_=terms[bins.index(g)]
        assert sorted(perm)==list(range(len(g)))
        for i,s in enumerate(g):
            assert allowed[s,g[perm[i]]]
            for j,t in enumerate(g):
                if allowed[s,t]:
                    assert x[i]+y[j]<=a[i,j]
                    if perm[i]==j:
                        assert x[i]+y[j]==a[i,j]
    value,order=solve(bins,terms,allowed,dual)
    assert sorted(order)==list(range(221))
    return value,order

def main():
    rows=iter((HERE/'linkage-code.txt').read_text().splitlines()[1:])
    for m,b in [('none',0)]+[(name,b) for name in ['neural','table','both'] for b in (6,8,10,12,16,'exact')]:
        row=next(rows).split()
        assert row[:2]==[m,str(b)]
        allowed=masks(m,b)
        generated=geometry(bins)
        if m!='none':
            generated &= accept(data[m],b)
        np.testing.assert_array_equal(allowed,generated)
        assert np.all(allowed==allowed.T)
        v,order=prove(move_terms(bins),allowed)
        moved=sum(i!=j for i,j in enumerate(order))
        assert v*221==moved
        assert list(map(int,row[2:6]))==[sum(i!=j and allowed[i,j] for i,j in edges),
                len({i for i,j in edges if i!=j and allowed[i,j]}),moved,
                sum(not allowed[i,j] for i,j in enumerate(ids))]
        for t,expected in zip(TIMES,row[6:],strict=True):
            best,order=prove(costs[t],allowed)
            c.close(replay(t,order),float(best))
            assert f'{float(best):.14e}'==expected
            assert (best>1e-12)==(m=='none')
    assert not list(rows)

if __name__=='__main__':
    main()
