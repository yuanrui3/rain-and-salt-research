"""Check prices on legal edges in original units and replay the common witness."""
from linkage import HERE,sha256,PLAN,Fraction,EPS,c,np,limited,mix,penalize,count
from test_registration_trace import bins,costs,d
from registration_trace import evaluate

assert __debug__ and sha256((HERE/'LinkagePlan.md').read_bytes()).hexdigest()==PLAN
rows=(HERE/'linkage.txt').read_text().splitlines()
tag,lo,hi,key,source,order=rows[-1].split()
assert tag=='bounds' and source=='prior'
assert order==(HERE/'registration-mix.txt').read_text().splitlines()[-1].split()[-1]
assert len(rows)==103
assert max(range(101),key=lambda k:int(rows[k+1].split()[1]))==int(key)
for k,line in enumerate(rows[1:-1]):
    weight,lower,n,early,late,price,intercept=line.split()
    assert int(weight)==k and int(lower)<=int(lo) and int(lower)<=int(n)
    assert min(float(early),float(late))<1e-12
    p,r=Fraction(price),Fraction(intercept)
    assert p>0 and r+(int(lower)-2)*p<=221*EPS<r+int(lower)*p

k=int(key)
p,r=map(Fraction,rows[k+1].split()[-2:])
terms=penalize(list(mix(costs,k)),p)
def dual(g,a,perm,u,v,radius):
    index=bins.index(g)
    denom=terms[index][1]
    assert sorted(perm)==list(range(len(g)))
    for i,s in enumerate(g):
        assert d(s,g[perm[i]])<=1
        for j,t in enumerate(g):
            if d(s,t)>1:
                continue
            def edge(time):
                table,scale=costs[time][index]
                return Fraction(table[i,j],scale)
            cost=(k*edge(3)+(100-k)*edge(7))/100+p*(s!=t)
            potential=Fraction(u[i]+v[j],denom)
            assert potential<=cost
            if j==perm[i]:
                assert potential==cost
best,_=limited(bins,terms,1,dual)
assert 221*best==r
assert r+(int(lo)-2)*p<=221*EPS

def replay_order(ids):
    assert sorted(ids)==list(range(221)) and max(d(i,j) for i,j in enumerate(ids))<=1
    assert count(ids)%2==0
    table=c.trial.fit(*c.trial.training())
    for t in c.TIMES:
        states,target=c.ref.oracle(t)
        assert np.array_equal(states,states[:,ids])
        def normal(name):
            a=c.render(states,name,table)
            delta=a[1,ids]-a[0]-(target[1,ids]-target[0])
            return np.linalg.norm(delta[:,:3],axis=1).mean()
        gap=normal('table')-normal('neural')
        c.close(gap,float(evaluate(bins,costs[t],ids)))
        if t in (3,7,8):
            assert gap>1e-12

ids=np.array(list(map(int,order.split(','))))
assert count(ids)==int(hi)
replay_order(ids)
