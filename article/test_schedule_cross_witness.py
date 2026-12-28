from schedule_cross_witness import HERE,PLAN,sha256,np
from schedule_proxy import capture,view,S
assert __debug__ and sha256((HERE/'ScheduleCrossWitnessPlan.md').read_bytes()).hexdigest()==PLAN
ref,data=capture()
gate=S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
goal=view(ref,target=True)
groups=[s.split()[0] for s in (HERE/'schedule-cross.txt').read_text().splitlines() if ' open ' in s]
assert len(groups)==4
for g,row in zip(groups,(HERE/'schedule-cross-witness.txt').read_text().splitlines()[1:],strict=True):
    group,source,switch,late,*values=row.split()
    assert g==group and source=='bound'
    ids=list(map(int,late.split(',')))
    assert ids==sorted(set(ids)) and min(ids)>=0 and max(ids)<164
    pick=2*np.isin(np.arange(164),ids)
    def score(name):
        raw=view(data[name],np.tile(gate,(1,2)))
        scores=[]
        for j in [1,2]:
            e=raw[j]-np.tile(goal[j],(1,2,1,1))
            d=e[np.arange(164),pick]-e[np.arange(164),pick+1]
            scores.append(np.linalg.norm(d,axis=-1).mean())
        return np.array(scores)
    gaps=np.concatenate([score(name)-score('coarse') for name in g.split(',')])
    np.testing.assert_allclose(gaps,list(map(float,values)),atol=1e-14,rtol=0)
    assert max(gaps)<-1e-9
