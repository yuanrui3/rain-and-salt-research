"""Separate full-branch endpoint residuals and scalar timing oracle."""
from schedule_proxy import HERE,sha256,PLAN,np,S,choose,capture,evaluate,view

assert __debug__ and sha256((HERE/'ScheduleProxyPlan.md').read_bytes()).hexdigest()==PLAN
x = np.array([[255,0,5,10],[8,2,8,2]],dtype=np.uint8)
y = np.array([[0,0,0,0],[6,3,6,3]],dtype=np.uint8)
assert choose(x,y,'smaller')[0].tolist()==[[True,False],[False,False]]
assert choose(x,y,'larger')[0].tolist()==[[False,True],[False,False]]
ref,data = capture()
archive = (HERE.parent/'penalties'/'weather.txt').read_text().splitlines()
means = {(r[1],r[2]):np.array([float(r[i]) for i in (6,8,10)]) for r in map(str.split,archive)
         if r[0]=='errors' and r[1] in data}
rows = iter((HERE/'schedule-proxy.txt').read_text().splitlines()[1:])
target = view(ref,target=True)
gate = S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
for arm,rule,mode,late,tied,a,b in evaluate(ref,data):
    p,q = [S.packed(data[name])[...,2].astype(int) for name in (arm,'coarse')]
    for h in [0,1]:
        other = p.copy()
        other[:,1-h::2] = 255-other[:,1-h::2]
        assert np.array_equal(choose(other,q,rule)[0][:,h],late[:,h])
        for i in range(164):
            u,v = [abs(p[i,j]-q[i,j]) for j in (h,h+2)]
            assert tied[i,h]==(u==v)
            assert late[i,h]==(rule=='late' or rule=='smaller' and v<u or rule=='larger' and v>u)
    for name,pred in [(arm,a),('coarse',b)]:
        mask = np.tile(gate,(1,2)) if mode=='reference' else None
        for j,(truth,values) in enumerate(zip(target,view(data[name],mask),strict=True)):
            residual = values-np.tile(truth,(1,2,1,1))
            wet,dry = [np.where(late[:,h,None,None],residual[:,h+2],residual[:,h]) for h in (0,1)]
            ans = np.sqrt(((wet-dry)**2).sum(axis=-1)).mean(axis=-1)
            np.testing.assert_allclose(pred[:,j],ans,atol=1e-12,rtol=0)
        if mode=='reference' and rule in ('early','late'):
            np.testing.assert_allclose(pred.mean(axis=0),means[name,rule],rtol=0,atol=1e-9)
    row = next(rows).split()
    assert row[:3]==[arm,rule,mode]
    assert list(map(int,row[3:6]))==[tied.sum(),late.sum(),np.sum(late[:,0]^late[:,1])]
    gap = a.mean(axis=0)-b.mean(axis=0)
    np.testing.assert_allclose(list(map(float,row[6:9])),gap,atol=1e-15,rtol=0)
    assert list(map(int,row[9:]))==[max(gap[1:]) < -1e-9,max(gap)<-1e-9]
assert not list(rows)
