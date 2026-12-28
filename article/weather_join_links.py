"""Dual lower bound and witness for the number of misplaced storm-site links."""
from itertools import combinations
from weather_join_storm import HERE,sha256,data,METHODS,FIELDS,integers,edges,linear,score,encode,Q,np

PLAN='557a529df3533a54f53bb25087c3a72df7e9bb4ee146f68ebd2d793e3ff662a6'

def moved(p):
    return int((np.array(p)!=np.arange(len(p[0]))).sum())

def paid(z,price):
    return z*price.denominator+(1-np.eye(z.shape[1],dtype=object))*price.numerator

def bracket(z):
    orig=[list(range(len(t))) for t in z]
    free=linear(z)[0]
    left=(0,score(z,orig),orig)
    right=(moved(free),score(z,free),free)
    assert left[1]>=0>right[1]
    for step in range(1,101):
        price=Q(left[1]-right[1],right[0]-left[0])
        p=linear(paid(z,price))[0]
        n,v=moved(p),score(z,p)
        bound=v+price*n
        lower=int(bound//price)+1
        chord=left[1]+price*left[0]
        assert bound<=chord
        if v<0 and n<right[0]:
            right=n,v,p
        elif v>=0 and n>left[0]:
            left=n,v,p
        if bound==chord or lower==right[0]:
            break
    return step,price,bound,lower,p,right[2]

def neighbors(orders):
    for h,p in enumerate(orders):
        seen=set()
        for i in range(len(p)):
            if i in seen or p[i]==i:
                continue
            a=p.copy()
            j=i
            while j not in seen:
                seen.add(j)
                a[j]=j
                j=p[j]
            yield h,a
    for h,p in enumerate(orders):
        for i,j in combinations(range(len(p)),2):
            a=p.copy()
            a[i],a[j]=p[j],p[i]
            yield h,a

def improve(z,orders):
    best=orders
    n=limit=moved(orders)
    v=score(z,orders)
    for h,p in neighbors(orders):
        old=orders[h]
        size=n+sum((i!=a)-(i!=b) for i,(a,b) in enumerate(zip(p,old)))
        if size<limit and v+sum(row[a]-row[b] for row,a,b in zip(z[h],p,old))<0:
            limit=size
            best=orders[:h]+[p]+orders[h+1:]
    return best

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'WeatherJoinLinksPlan.md').read_bytes()).hexdigest()==PLAN
    predictions=data()
    records={k:integers([edges(predictions[m][0][...,s]) for m in METHODS]) for k,s in FIELDS.items()}
    unit,(a,b,_)=records['normal']
    z=b-a
    step,price,bound,low,opt,win=bracket(z)
    best=improve(z,win) if low<moved(win) else win
    assert score(z,best)<0 and low<=moved(best)
    print('steps price intercept lower upper')
    print(step,price/unit,bound/unit,low,moved(best))
    for name,order in [('penalized',opt),('endpoint',win),('witness',best)]:
        print(name,moved(order),encode(order))
    for field,(scale,(x,y,_)) in records.items():
        r,s=[float(Q(score(matrix,best),scale*164*16))**.5 for matrix in [x,y]]
        print(field,*(f'{v:.14e}' for v in (r,s,100*(s/r-1))))
