"""Check one-channel limits with exact count DP and replay every witness."""
from itertools import product
from schedule_alias_exception import HERE,sha256,PLAN,solve,cases,np
from schedule_proxy import capture,view,S

assert __debug__ and sha256((HERE/'ScheduleAliasExceptionPlan.md').read_bytes()).hexdigest()==PLAN


def minimum(d,t,n,scale):
    vals = [0]
    for a,b in d:
        u,v = (a,b) if not t else (b,a)
        prev = vals
        vals = [prev[0]+u]+[min(prev[i]+u,prev[i-1]+v) for i in range(1,len(prev))]+[prev[-1]+v]
    return next((str(i) for i,k in enumerate(vals) if k*10**9 < -n*scale),'-')


for toy in product([[(0,0),(0,0)],[(-3,1),(1,-3)],[(2,-1),(-1,2)],[(-1,-1),(0,0)]],repeat=3):
    x = np.array(toy,object)
    for s,t in product([1,10**9],[0,1]):
        row = solve(x,s,t)
        possible = [sum(i!=t for i in p) for p in product([0,1],repeat=3)
                    if max(x[np.arange(3),p].sum(axis=0))*10**9 < -3*s]
        assert row[2]==min(possible,default='-')
assert solve(np.array([[[0,0],[-1,-1]]],object),10**9,0)[2]=='-'
ref,data = capture()
gate = S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
goal = view(ref,target=True)
rows = iter((HERE/'schedule-alias-exception.txt').read_text().splitlines()[1:])
prior = (HERE/'schedule-alias.txt').read_text().splitlines()[26:]
for name,d,b,v,s in cases():
    full, = [r.split() for r in prior if r.startswith(name+' bytes ')]
    x = v[:,:,2:]
    for t in [0,1]:
        row = next(rows).split()
        assert row[:2]==[name,str(t)]
        assert row[2:]==list(map(str,solve(x,s,t)))
        assert [minimum(x[:,:,j],t,len(x),s) for j in (0,1)]==row[2:4]
        assert (row[4]=='-')==(full[10]=='bound')
        if row[4]=='-':
            assert '-' in row[2:4]
            continue
        ids = list(map(int,row[6].split(',')))
        assert ids==sorted(set(ids)) and len(ids)==int(row[4])==max(map(int,row[2:4]))
        assert all(any(x[i,0]!=x[i,1]) for i in ids)
        branch = np.array([int(t^(i in ids)) for i in range(164)])
        avgs = []
        for method in (name,'coarse'):
            raw = view(data[method],np.tile(gate,(1,2)))
            arm = []
            for j in [1,2]:
                e = raw[j]-np.tile(goal[j],(1,2,1,1))
                pairs = e[np.arange(164),2*branch]-e[np.arange(164),2*branch+1]
                arm.append(np.linalg.norm(pairs,axis=-1).mean())
            avgs.append(np.array(arm))
        gaps = avgs[0]-avgs[1]
        np.testing.assert_allclose(gaps,list(map(float,row[7:])),rtol=0,atol=1e-14)
        assert max(gaps)<-1e-9
assert not list(rows)
