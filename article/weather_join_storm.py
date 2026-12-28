"""Pooled assignments with independently permuted storms and a common schedule join."""
from weather_join import HERE,sha256,data,assign,METHODS,FIELDS,Q,np

PLAN='657cc735d29e3aab8753953332abb77b5a5894e8ecb9bc4bf7dc3ff9d4bb449b'

def edges(pred):
    wet=pred[:,2]-pred[:,0]
    dry=pred[:,3]-pred[:,1]
    return ((wet[:,:,None]-dry[:,None,:])**2).sum(axis=-1)

def integers(arrays):
    unit=max(float(z).as_integer_ratio()[1] for m in arrays for z in m.flat)
    def exact(m):
        return np.array([int(float(z)*unit) for z in m.flat],object).reshape(m.shape)
    return unit,[exact(m) for m in arrays]

def score(a,perms):
    return sum(row[j] for matrix,p in zip(a,perms,strict=True) for row,j in zip(matrix,p,strict=True))

def linear(costs,sign=1):
    results=[]
    varying=0
    for z in costs:
        w=sign*z
        x,y=w[:,0]-w[0,0],w[0]
        if np.array_equal(w,x[:,None]+y):
            results.append((list(range(len(z))),x.tolist(),y.tolist()))
        else:
            varying+=1
            results.append(assign(w.tolist()))
    return [r[0] for r in results],varying,results

def ratio(a,b,sign):
    idx=[list(range(len(z))) for z in a]
    value=Q(score(b,idx),score(a,idx))
    for step in range(1,101):
        p,q=value.as_integer_ratio()
        order,varying,_=linear(q*b-p*a,sign)
        num,den=score(b,order),score(a,order)
        if num*q==den*p:
            return order,varying,step
        assert sign*(num*q-den*p)<0
        value=Q(num,den)
    return None

def encode(orders):
    return '.'.join(''.join(format(i,'x') for i in row) for row in orders)

def main():
    assert __debug__ and sha256((HERE/'WeatherJoinStormPlan.md').read_bytes()).hexdigest()==PLAN
    captures=data()
    print('field objective varying iterations floor square_gap main both coarse percent orders')
    for label,sel in FIELDS.items():
        unit,(a,b,c)=integers([edges(captures[k][0][...,sel]) for k in METHODS])
        denom=unit*164*16
        floor=Q(score(a,linear(a)[0]),denom)
        for obj in ('gap','ratio'):
            for suffix,sign in [('min',1),('max',-1)]:
                if obj=='gap':
                    orders,vary,_=linear(b-a,sign)
                    steps=1
                else:
                    answer=ratio(a,b,sign) if floor>0 else None
                    if answer is None:
                        print(label,obj+'_'+suffix,'open')
                        continue
                    orders,vary,steps=answer
                values=[Q(score(m,orders),denom) for m in [a,b,c]]
                x,y,z=[float(v)**.5 for v in values]
                result=[floor,values[1]-values[0],x,y,z,100*(y/x-1) if x else float('nan')]
                print(label,obj+'_'+suffix,vary,steps,*(f'{float(v):.14e}' for v in result),encode(orders))

if __name__=='__main__':
    main()
