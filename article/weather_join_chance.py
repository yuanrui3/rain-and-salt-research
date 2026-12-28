"""Exact moments under two synthetic permutation controls."""
from weather_join_storm import HERE,sha256,data,METHODS,FIELDS,integers,edges,Q,np

PLAN='c9ae96e3d66be61047cfbbf0335fef476b2303fc964946cddf7bd0edecba6fbd'

def moments(a):
    n=len(a)
    total=a.sum()
    residual=n*n*a-n*(a.sum(axis=1)[:,None]+a.sum(axis=0)[None,:])+total
    return Q(total,n),Q((residual**2).sum(),(n-1)*n**4)

def aggregate(z,shared):
    parts=[moments(z.sum(axis=0))] if shared else [moments(a) for a in z]
    return tuple(map(sum,zip(*parts)))

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'WeatherJoinChancePlan.md').read_bytes()).hexdigest()==PLAN
    records=data()
    print('field control mean sd mean_over_sd cantelli exclusion')
    for field,sel in FIELDS.items():
        u,(a,b,c)=integers([edges(records[m][0][...,sel]) for m in METHODS])
        for shared in (True,False):
            mean,var=aggregate(b-a,shared)
            assert mean>0 and var>0
            scale=u*164*16
            values=[float(mean/scale),float(var/scale**2)**.5,
                    float(mean**2/var)**.5,float(var/(var+mean**2))]
            print(field,'common' if shared else 'independent',*(f'{v:.14e}' for v in values),
                  'zero' if shared or field=='rough' else 'none')
