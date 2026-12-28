"""Enumerate only the storm pairs whose assignment can change the gap."""
from itertools import combinations
from math import comb
from weather_join_storm import HERE,sha256,edges,integers,data,FIELDS,METHODS,linear,assign,score,encode,Q,np

PLAN='712146fa84f6b36f3057f0f381c55909e5aa606d595eff3e49e070d89d23cd55'

def active(z):
    return list(map(int,np.flatnonzero((z-z[:,:,:1]-z[:,:1,:]+z[:,:1,:1]!=0).any(axis=(1,2)))))

def solve(z,mode,check=None):
    ids=active(z)
    single,_,duals=linear(z)
    if check:
        for a,args in zip(z,duals):
            check(a,*args)
    best_each=[sum(x)+sum(y) for _,x,y in duals]
    total=z.sum(axis=0)
    count=0
    for k in range(len(ids)+1):
        n=comb(len(ids),k)
        if count+n>10000:
            return
        count+=n
        best=None
        ties=0
        for group in combinations(ids,k):
            remaining=total-sum(z[i] for i in group)
            if mode=='free':
                perm,x,y=assign(remaining.tolist())
                if check:
                    check(remaining,perm,x,y)
                value=sum(x)+sum(y)
            else:
                perm=list(range(16))
                value=remaining.trace()
            value+=sum(best_each[i] for i in group)
            ties+=int(value==0)
            if best is None or value<best[0]:
                best=(value,group,perm)
        value,group,perm=best
        orders=[single[i] if i in group else perm for i in range(len(z))]
        assert score(z,orders)==value
        yield k,n,ties,value,group,perm,orders
        if value<0:
            return

def main():
    assert __debug__ and sha256((HERE/'WeatherJoinExceptionsPlan.md').read_bytes()).hexdigest()==PLAN
    captures=data()
    pairs={}
    for field,sel in FIELDS.items():
        unit,(a,b,c)=integers([edges(captures[m][0][...,sel]) for m in METHODS])
        pairs[field]=(unit,a,b)
    u,r,s=pairs['rough']
    assert score(s-r,linear(s-r)[0])>0
    scale,a,b=pairs['normal']
    z=b-a
    print('active',','.join(map(str,active(z))))
    print('mode k tested zero gap exceptions')
    for mode in ('identity','free'):
        for k,n,ties,value,group,perm,orders in solve(z,mode):
            print(mode,k,n,ties,f'{float(Q(value,scale*164*16)):.14e}',','.join(map(str,group)) or '-')
            if value<0:
                print('witness',mode,encode([perm]),encode(orders))
                for field,(unit,x,y) in pairs.items():
                    main,both=[float(Q(score(m,orders),unit*164*16))**.5 for m in [x,y]]
                    print('drift',mode,field,*(f'{v:.14e}' for v in [main,both,100*(both/main-1)]))
        if value>=0:
            print('unresolved',mode)

if __name__=='__main__':
    main()
