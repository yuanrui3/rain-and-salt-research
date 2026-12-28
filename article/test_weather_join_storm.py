"""Check every storm certificate and independently replay both contrasts."""
from itertools import permutations,product
from weather_join_storm import HERE,sha256,PLAN,edges,integers,linear,ratio,Q,np,METHODS,FIELDS,data

assert __debug__ and sha256((HERE/'WeatherJoinStormPlan.md').read_bytes()).hexdigest()==PLAN
def total(a,orders):
    return sum(z[range(len(z)),order].sum() for z,order in zip(a,orders,strict=True))

def verify(a,orders,sign):
    _,vary,duals=linear(a,sign)
    assert len(orders)==len(a)
    for z,order,(_,x,y) in zip(a,orders,duals,strict=True):
        assert sorted(order)==list(range(len(x)))
        assert all(x[i]+y[j]==sign*z[i,j] for i,j in enumerate(order))
        assert all(x[i]+y[j]<=sign*z[i,j] for i,j in np.ndindex(z.shape))
    return vary

def decode(text):
    orders=[[int(ch,16) for ch in s] for s in text.split('.')]
    assert len(orders)==164 and all(sorted(row)==list(range(16)) for row in orders)
    return orders

def toy():
    rng=np.random.default_rng(810)
    disagreement=False
    for _ in range(8):
        a,b=rng.integers(1,20,size=(2,2,3,3)).astype(object)
        pooled=[]
        per=[]
        for p in product(permutations(range(3)),repeat=2):
            pooled.append(Q(total(b,p),total(a,p)))
            per.append(sum(Q(total([y],[s]),total([x],[s])) for x,y,s in zip(a,b,p))/2)
        for sign,op in ((1,min),(-1,max)):
            ids,_,_=ratio(a,b,sign)
            r=Q(total(b,ids),total(a,ids))
            assert r==op(pooled)
            disagreement|=pooled[per.index(op(per))]!=op(pooled)
    assert disagreement

def main():
    toy()
    records=data()
    def rows(stem):
        return [s.split() for s in (HERE/(stem+'.txt')).read_text().splitlines()[1:]]
    scores=rows('weather-join-storm')
    assert len(scores)==8
    for field,sel in FIELDS.items():
        unit,(a,b,c)=integers([edges(records[k][0][...,sel]) for k in METHODS])
        floor_ids=linear(a)[0]
        verify(a,floor_ids,1)
        floor=Q(total(a,floor_ids),unit*164*16)
        assert floor>0 and not c.any()
        def rms(method,p):
            f,y=records[method]
            residual=(f-y)[...,sel]
            d=residual[:,1::2][np.arange(164)[:,None,None],np.arange(2)[None,:,None],p[:,None,:]]
            diff=residual[:,::2]-d
            return np.sqrt((np.linalg.norm(diff[:,1]-diff[:,0],axis=-1)**2).mean())
        original=[r for r in rows('weather-join') if r[:2]==[field,'registered']][0]
        for m,v in zip(METHODS,original[4:7],strict=True):
            assert abs(rms(m,np.tile(np.arange(16),(164,1)))-float(v))<1e-12
        limits={}
        for row in (z for z in scores if z[0]==field):
            _,obj,count,steps,low,gap,*rest=row
            assert f'{float(floor):.14e}'==low
            ids=decode(row[-1])
            x,y=total(a,ids),total(b,ids)
            sign=1 if obj.endswith('min') else -1
            z=b-a if obj.startswith('gap') else x*b-y*a
            assert verify(z,ids,sign)==int(count)
            assert f'{float(Q(y-x,164*16*unit)):.14e}'==gap
            u,v,w=[rms(m,np.array(ids)) for m in METHODS]
            np.testing.assert_allclose([u,v,w,100*(v/u-1)],list(map(float,rest[:4])),atol=1e-12,rtol=0)
            assert w==0 and abs(v*v-u*u-float(gap))<1e-12
            limits[obj]=float(gap if obj.startswith('gap') else rest[3])
        for key,stem,j in [('gap','weather-join',3),('ratio','weather-join-ratio',7)]:
            for row in rows(stem):
                if row[0]==field:
                    assert limits[key+'_min']-1e-12<=float(row[j])<=limits[key+'_max']+1e-12

if __name__=='__main__':
    main()
