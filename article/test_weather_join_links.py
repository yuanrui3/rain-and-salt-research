"""Check the priced lower bound, direct contrasts and exhaustive small fixtures."""
from itertools import permutations,product
from weather_join_links import (HERE,PLAN,sha256,data,FIELDS,METHODS,integers,edges,np,
                                Q,paid,bracket,improve,linear,moved)
from test_weather_join_storm import verify,total,decode

assert __debug__ and sha256((HERE/'WeatherJoinLinksPlan.md').read_bytes()).hexdigest()==PLAN
def toy():
    rng=np.random.default_rng(7221)
    tested=0
    for _ in range(50):
        z=rng.integers(-8,12,size=(2,3,3)).astype(object)
        feasible=[moved(p) for p in product(permutations(range(3)),repeat=2) if total(z,p)<0]
        if not feasible or min(feasible)==0:
            continue
        tested+=1
        _,price,bound,low,opt,win=bracket(z)
        assert bound==min(total(z,p)+price*moved(p) for p in product(permutations(range(3)),repeat=2))
        assert low<=min(feasible)<=moved(improve(z,win))
    assert tested>10

def main():
    toy()
    rows=[s.split() for s in (HERE/'weather-join-links.txt').read_text().splitlines()]
    _,p,b,low,high=rows[1]
    price,bound=Q(p),Q(b)
    assert low==high=='14' and 13*price<=bound<14*price
    capture=data()
    scale,(a,h,_)=integers([edges(capture[m][0][...,:3]) for m in METHODS])
    cost=h-a
    matrix=paid(cost,price*scale)
    opt,endpoint,orders=[decode(row[2]) for row in rows[2:5]]
    verify(matrix,opt,1)
    assert Q(total(cost,opt),scale)+moved(opt)*price==bound
    assert all(moved(order)==int(row[1]) for order,row in zip([opt,endpoint,orders],rows[2:5]))
    assert total(cost,orders)<0 and moved(orders)==int(high)
    assert total(cost,endpoint)<0
    for k,field in enumerate(FIELDS):
        values=[]
        for name in METHODS:
            forecast,ref=capture[name]
            e=(forecast-ref)[...,FIELDS[field]]
            pair=[]
            for t,order in zip(e,orders):
                early=t[0]-t[1,order]
                late=t[2]-t[3,order]
                pair.append(np.sum((early-late)**2,axis=-1))
            values.append(np.sqrt(np.mean(pair)))
        x,y,z=values
        assert z==0 and (y<x)==(field=='normal')
        assert rows[5+k][0]==field
        np.testing.assert_allclose([x,y,100*(y/x-1)],list(map(float,rows[5+k][1:])),atol=1e-12,rtol=0)

if __name__=='__main__':
    main()
