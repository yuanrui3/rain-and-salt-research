"""Check attainable rankings, exact primal-dual equality and all saved permutations."""
from registration_rank import HERE,sha256,PLAN,c,np,matrices,gap,solve,EPS,combinations

assert __debug__ and sha256((HERE/'RegistrationRankPlan.md').read_bytes()).hexdigest()==PLAN

def proof(a,p,x,y):
    assert sorted(p)==list(range(len(a)))
    for i,row in enumerate(a):
        assert all(x[i]+y[j]<=v for j,v in enumerate(row))
        assert x[i]+y[p[i]]==row[p[i]]

# Independent extrema allow a score of 3 versus 1, yet the shared gap is always -1.
toy=np.array([[0,3],[3,0]],object)
a=np.stack([toy,toy],axis=2)
assert solve([[0,1]],gap([(a,1)],[(a+1,1)],0),1,proof)[0]==-1
raw=(HERE/'registration-rank.txt').read_text().splitlines()
bank={}
for line in raw[181:]:
    tag,num,indices=line.split()
    assert tag=='order' and int(num)==len(bank)
    ids=list(map(int,indices.split(',')))
    assert sorted(ids)==list(range(221))
    bank[num]=ids
table=c.trial.fit(*c.trial.training())
seen=set()
used=set()
records=iter(raw[1:181])
for t in c.TIMES:
    states,target=c.ref.oracle(t)
    groups,costs=matrices(states,target,table)
    outputs={name:c.render(states,name,table) for name in c.METHODS}
    def direct(name,indices):
        delta=outputs[name][1,indices]-outputs[name][0]-(target[1,indices]-target[0])
        return np.mean(np.linalg.norm(delta[:,:3],axis=1) if k else abs(delta[:,3]))
    for k,channel in enumerate('RN'):
        for left,right in combinations(c.METHODS,2):
            time,label,a,b,reg,peak,status,code=next(records).split()
            assert int(time)==t and label==channel and {a,b}=={left,right}
            ids=bank[code]
            used.add(code)
            assert np.array_equal(states[:,ids],states)
            before=direct(a,slice(None))-direct(b,slice(None))
            after=direct(a,ids)-direct(b,ids)
            c.close([before,after],[float(reg),float(peak)])
            matrix=gap(costs[a],costs[b],k)
            best,_=solve(groups,matrix,1,proof)
            assert f'{float(best):.14e}'==peak
            assert before<=1e-12
            if abs(before)<=1e-12:
                alt,_=solve(groups,matrix,-1,proof)
                assert best>=alt and (best!=alt or a==left)
                assert status==('split' if best>EPS else 'tie')
            else:
                assert status==('reverse' if best>EPS else 'stable')
            if status=='reverse':
                seen.add((t,label,a,b))
assert used==set(bank)
assert seen=={(t,'N','table','neural') for t in (3,7,8)}
