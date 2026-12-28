"""Independent exception costs, per-subset dual checks and signed witness replay."""
from weather_join_exceptions import HERE,PLAN,sha256,data,FIELDS,METHODS,edges,integers,solve,np,Q
from test_weather_join_storm import decode,total
from math import comb

assert __debug__ and sha256((HERE/'WeatherJoinExceptionsPlan.md').read_bytes()).hexdigest()==PLAN
def proof(z,p,x,y):
    assert sorted(p)==list(range(16))
    assert all(x[i]+y[j]<=z[i,j] for i,j in np.ndindex(z.shape))
    assert sum(x)+sum(y)==sum(z[i,j] for i,j in enumerate(p))

captures=data()
unit,(a,b,c)=integers([edges(captures[m][0][...,:3]) for m in METHODS])
z=b-a
rows=(HERE/'weather-join-exceptions.txt').read_text().splitlines()
active=[i for i,t in enumerate(z) if np.any(t+t[-1,-1]!=t[:,-1:]+t[-1:,:])]
assert len(active)==12 and rows[0]=='active '+','.join(map(str,active))
prior=(HERE/'weather-join-storm.txt').read_text().splitlines()
orders=decode(next(r for r in prior if r.startswith('normal gap_min ')).split()[-1])
gains=sorted([t.trace()-t[range(16),p].sum() for p,t in zip(orders,z)],reverse=True)
entries=iter(rows[2:])
for mode in ('identity','free'):
    outcomes=list(solve(z,mode,proof))
    for k,n,ties,value,indices,perm,chosen in outcomes:
        record=next(entries).split()
        assert record[:4]==[mode,str(k),str(comb(12,k)),str(ties)] and not ties
        assert record[4]==f'{float(Q(value,unit*164*16)):.14e}'
        assert record[5]==(','.join(map(str,indices)) or '-')
        inside=sum(z[i,range(16),orders[i]].sum() for i in indices)
        outside=z[[i for i in range(164) if i not in indices]].sum(axis=0)
        assert inside+outside[range(16),perm].sum()==value
        if mode=='identity':
            assert value==sum(t.trace() for t in z)-sum(gains[:k])
        assert (value<0)==(k==3)
    assert len(outcomes)==4
    tag,name,initial,full=next(entries).split()
    assert tag=='witness' and name==mode
    ids=np.array(decode(full))
    assert np.array_equal(ids,chosen)
    default=[int(v,16) for v in initial]
    assert default==perm and list(np.flatnonzero((ids!=default).any(axis=1)))==list(indices)
    for field,sel in FIELDS.items():
        vals=[]
        for m in METHODS:
            f,y=captures[m]
            e=(f-y)[...,sel]
            dry=e[:,1::2][np.arange(164)[:,None,None],np.arange(2)[None,:,None],ids[:,None,:]]
            contrast=e[:,::2]-dry
            vals.append(np.sqrt(np.mean(np.sum((contrast[:,1]-contrast[:,0])**2,axis=-1))))
        main,both,coarse=vals
        assert coarse==0 and (both<main)==(field=='normal')
        row=next(entries).split()
        assert row[:3]==['drift',mode,field]
        np.testing.assert_allclose([main,both,100*(both/main-1)],list(map(float,row[3:])),atol=1e-12,rtol=0)
assert not list(entries)
