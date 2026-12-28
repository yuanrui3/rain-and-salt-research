"""Check exact ratio certificates against every entry and replay the endpoints."""
from itertools import permutations
from weather_join_ratio import HERE,PLAN,sha256,data,matrix,assign,FIELDS,METHODS,Q,integers,optimize
import numpy as np

assert __debug__ and sha256((HERE/'WeatherJoinRatioPlan.md').read_bytes()).hexdigest()==PLAN
rng=np.random.default_rng(611)
for n in range(1,7):
    a,b=rng.integers(1,15,size=(2,n,n)).tolist()
    values=[Q(sum(b[i][j] for i,j in enumerate(p)),sum(a[i][j] for i,j in enumerate(p)))
            for p in permutations(range(n))]
    for sign,op in [(1,min),(-1,max)]:
        assert optimize(a,b,sign)[1]==op(values)

pred=data()
rows=iter((HERE/'weather-join-ratio.txt').read_text().splitlines()[1:])
for field,sel in FIELDS.items():
    tables=[matrix(pred[m][0][...,sel]) for m in METHODS]
    scale,(a,b)=integers(tables)
    p,u,v=assign(a)
    floor=Q(sum(u)+sum(v),scale*164*16)
    assert floor>0
    for label,sign in [('min',1),('max',-1)]:
        row=next(rows).split()
        assert row[:2]==[field,label]
        steps,r,ids,x,y=optimize(a,b,sign)
        assert Q(row[8])==r and sum(x)+sum(y)==0 and int(row[2])==steps
        assert sorted(ids)==sorted(p)==list(range(16)) and ids==list(map(int,row[9].split(',')))
        assert int(row[3])==sum(i!=j for i,j in enumerate(ids))
        assert row[4]==f'{float(floor):.14e}'
        for i in range(16):
            for j in range(16):
                m,h=[Q(float(t[i,j])) for t in tables[:2]]
                z=Q(u[i]+v[j],scale)
                w=Q(x[i]+y[j],scale*r.denominator)
                assert z<=m and (j!=p[i] or z==m)
                assert w<=sign*(h-r*m) and (j!=ids[i] or w==sign*(h-r*m))
        def rms(name):
            forecast,target=pred[name]
            residual=(forecast-target)[...,sel]
            contrast=residual[:,::2]-residual[:,1::2][:,:,ids]
            return np.sqrt(np.mean(np.sum((contrast[:,1]-contrast[:,0])**2,axis=-1)))
        main,both=map(rms,METHODS[:2])
        np.testing.assert_allclose([main,both,100*(both/main-1)],list(map(float,row[5:8])),atol=1e-12,rtol=0)
        assert abs((both/main)**2-float(r))<1e-12
assert not list(rows)
