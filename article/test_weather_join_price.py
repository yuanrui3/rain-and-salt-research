"""Check the exact pooled bound and the witness directly on signed contrasts."""
from weather_join_price import HERE,PLAN,sha256,data,build,common,Q,N,CASES
from test_weather_join_late import check_optimum,contrasts,decode,total,FIELDS,np

assert __debug__ and sha256((HERE/'WeatherJoinPricePlan.md').read_bytes()).hexdigest()==PLAN
record=data()
rows=(HERE/'weather-join-price.txt').read_text().splitlines()[1:]
for case,row in zip(CASES,rows,strict=True):
    source,field,precision,result,tries,name,price,value,gap,r,n,p=row.split()
    d=int(precision)
    assert case==(source,field,d) and name=='R' and result=='excluded'
    u,tables,coarse,weights=common(build(record,source))
    a,b,_=tables[field]
    budget=Q(N,4*100**d)
    ids=decode(p)
    assert Q(price)==Q(2)**(int(tries)-21)
    num,den=Q(price).as_integer_ratio()
    matrix=den*(b-a)+num*coarse[0]
    ok=(coarse[0]<budget*u)&(coarse[1]<budget*u)
    check_optimum(matrix,ok,ids)
    assert Q(total(matrix,ids),u*den)==Q(value)>=budget*Q(price)
    assert Q(total(b-a,ids),u)==Q(gap)
    def ss(method,channel):
        v=contrasts(record[method],source,FIELDS[channel])
        return np.sum(v[np.arange(164)[:,None],np.arange(16),np.array(ids)]**2)
    np.testing.assert_allclose([ss('both',field)-ss('main',field),
                                (ss('coarse','rough')/N)**.5,(ss('coarse','normal')/N)**.5],
                               [float(Q(gap)),float(r),float(n)],atol=1e-12,rtol=0)
