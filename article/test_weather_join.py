"""Bound squared drift by duality, then replay signed contrasts at stored orders."""
from weather_join import HERE,PLAN,sha256,data,matrix,solve,FIELDS,METHODS,np,Q

assert __debug__ and sha256((HERE/'WeatherJoinPlan.md').read_bytes()).hexdigest()==PLAN
archive={(r[1],r[2]):r[-1] for line in (HERE.parent/'penalties/weather.txt').read_text().splitlines()
         if (r:=line.split()) and r[0]=='modes'}
predictions=data()
rows=iter((HERE/'weather-join.txt').read_text().splitlines()[1:])
for field,select in FIELDS.items():
    tables=[matrix(predictions[m][0][...,select]) for m in METHODS]
    assert all(a.shape==(16,16) for a in tables)
    for tag,sign in [('registered',0),('min',1),('max',-1)]:
        line=next(rows).split()
        assert line[:2]==[field,tag]
        ids=list(map(int,line[-1].split(',')))
        assert sorted(ids)==list(range(16))
        assert int(line[2])==sum(i!=j for i,j in enumerate(ids))
        arrays=[]
        for m in METHODS:
            pred,target=predictions[m]
            e=(pred-target)[...,select]
            early=e[:,0]-e[:,1][:,ids]
            late=e[:,2]-e[:,3][:,ids]
            value=np.sqrt(np.mean(np.linalg.norm(late-early,axis=-1)**2))
            arrays.append(value)
            if sign==0:
                assert ids==list(range(16))
                assert f'{value:.11f}'==archive[m,field]
        a,b,z=arrays
        assert z==0 and b>a
        np.testing.assert_allclose([b*b-a*a,a,b,z,100*(b/a-1)],list(map(float,line[3:8])),atol=1e-12,rtol=0)
        if sign:
            _,x,y,unit=solve(tables,sign)
            for i,u in enumerate(x):
                for j,v in enumerate(y):
                    exact=Q(float(tables[1][i,j]))-Q(float(tables[0][i,j]))
                    assert Q(u+v,unit)<=sign*exact
                    if j==ids[i]:
                        assert Q(u+v,unit)==sign*exact
            optimum=Q(sign*(sum(x)+sum(y)),unit*164*16)
            assert optimum>0 and f'{float(optimum):.14e}'==line[3]
assert not list(rows)
