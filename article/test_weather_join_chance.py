"""Uncentered scalar cross products and complete toy enumeration."""
from itertools import permutations,product
from weather_join_chance import HERE,PLAN,sha256,data,METHODS,FIELDS,integers,edges,Q,np,aggregate

assert __debug__ and sha256((HERE/'WeatherJoinChancePlan.md').read_bytes()).hexdigest()==PLAN
def direct(a):
    n=len(a)
    mean=Q(sum(map(sum,a)),n)
    e2=Q(sum(v*v for row in a for v in row),n)
    for i in range(n):
        for j in range(i):
            e2+=Q(2*(sum(a[i])*sum(a[j])-sum(x*y for x,y in zip(a[i],a[j]))),n*(n-1))
    return mean,e2-mean*mean

for z in [np.arange(18,dtype=object).reshape(2,3,3),np.array([[[0,1],[5,0]],[[1,0],[0,2]]],object)]:
    for common in (True,False):
        values=[]
        for orders in product(permutations(range(z.shape[1])),repeat=1 if common else 2):
            values.append(sum(row[j] for a,p in zip(z,orders*2 if common else orders) for row,j in zip(a,p)))
        mu=Q(sum(values),len(values))
        assert aggregate(z,common)==(mu,sum((v-mu)**2 for v in values)/len(values))

def read(name):
    return [l.split() for l in (HERE/name).read_text().splitlines()[1:]]
records=data()
rows=iter(read('weather-join-chance.txt'))
for field,sel in FIELDS.items():
    u,(a,b,_)=integers([edges(records[m][0][...,sel]) for m in METHODS])
    z=b-a
    for common in [True,False]:
        parts=[direct(z.sum(axis=0))] if common else [direct(t) for t in z]
        mu,var=map(sum,zip(*parts))
        assert (mu,var)==aggregate(z,common) and mu>0 and var>0
        if common:
            first=mu
        assert first==mu
        row=next(rows)
        assert row[:2]==[field,'common' if common else 'independent']
        scale=164*16*u
        np.testing.assert_allclose(list(map(float,row[2:6])),
            [float(mu/scale),float(var/scale**2)**.5,float(mu**2/var)**.5,1/(1+float(mu**2/var))],
            rtol=1e-13,atol=0)
        tag,index,file=('min',3,'weather-join.txt') if common else ('gap_min',5,'weather-join-storm.txt')
        bound,=[float(r[index]) for r in read(file) if r[:2]==[field,tag]]
        assert (row[-1]=='zero')==(bound>0)
assert not list(rows)
