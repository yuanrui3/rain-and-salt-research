"""Validate the edge inequality from the original signed residuals."""
from linkage_screen import HERE,PLAN,sha256,c,np,Q,EPS,screen,baseline,prepare,fmt
from test_registration_radius import check,d

assert __debug__ and sha256((HERE/'LinkageScreenPlan.md').read_bytes()).hexdigest()==PLAN
table=c.trial.fit(*c.trial.training())
bins,costs=prepare(table)
base=baseline(bins,table)
data={t:c.ref.oracle(t) for t in c.TIMES}
all_states=np.concatenate([s for s,_ in data.values()])
edges=[(i,j) for i in range(221) for j in range(221)
       if d(i,j)<=1 and np.array_equal(all_states[:,i],all_states[:,j])]
assert len(edges)==sum(d(i,j)<=1 for g in bins for i in g for j in g)

def errors(t):
    states,target=data[t]
    def distances(name):
        p=c.render(states,name,table)
        e=p-target
        return {(i,j):Q(float(np.sqrt(np.sum((e[1,j,:3]-e[0,i,:3])**2)))) for i,j in edges}
    return distances('table'),distances('neural')

a,b=errors(2)
diagnostic={e:a[e]+b[e] for e in edges}
ids=list(map(int,(HERE/'linkage-swap.txt').read_text().splitlines()[-1].split()[-1].split(',')))
w=sum(diagnostic[i,j] for i,j in enumerate(ids))/221
rows=(HERE/'linkage-screen.txt').read_text().splitlines()[1:]
limits=[]
for t,line in zip([3,7,8],rows[:-1],strict=True):
    x,y=errors(t)
    gap={e:x[e]-y[e] for e in edges}
    initial=sum(gap[i,i] for i in range(221))/221
    bad,k,s,r,lower,registered,zero=screen(bins,costs[t],base,check)
    assert not bad and initial==registered==zero<0
    assert (EPS-initial)/k==lower<w
    limits.append(lower)
    equal=[]
    for i,j in edges:
        gain=gap[i,j]-gap[j,j]
        assert gain<=k*diagnostic[i,j]
        if gain>0 and gain==k*diagnostic[i,j]:
            equal.append((i,j))
    assert min(equal)==(s,r)
    current=sum(gap[i,j] for i,j in enumerate(ids))/221
    assert EPS<current<=initial+k*w
    assert line.split()==[str(t),'0',fmt(k),str(s),str(r),fmt(lower),fmt(initial),fmt(zero),fmt(w)]
assert rows[-1]=='joint '+fmt(max(limits))
