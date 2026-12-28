"""Schedule-dependent registration and the zero-drift coarse control."""
from weather_join_storm import HERE,sha256,data,assign,METHODS,FIELDS,Q,np,integers,encode,score

PLAN='5fa95d30299d8b8546159db27ff6616e7256705ed432e13b6e493a989f8c9d06'
CHECKS=('all','channel','combined')
I,J=np.triu_indices(16,1)

def build(record,source):
    tables={}
    for field,sel in FIELDS.items():
        inputs=[]
        for method in METHODS:
            forecast,target=record[method]
            v=(forecast-target if source=='residual' else forecast)[...,sel]
            early=v[:,0]-v[:,1]
            late=v[:,2,:,None]-v[:,3,None,:]
            inputs.append(((late-early[:,:,None])**2).sum(axis=-1))
        tables[field]=integers(inputs)
    return tables

def masks(tables,field):
    one=tables[field][1][2]==0
    both=(tables['rough'][1][2]==0)&(tables['normal'][1][2]==0)
    assert both.diagonal(axis1=1,axis2=2).all()
    return np.ones_like(one),one,both

def best(z,mask):
    orders=[]
    for matrix,ok in zip(z,mask,strict=True):
        price=1+32*max(map(abs,matrix.flat))
        p,x,y=assign(np.where(ok,matrix,price).tolist())
        assert ok[np.arange(16),p].all()
        orders.append(p)
    return orders

def switches(z):
    baseline=z.diagonal(axis1=1,axis2=2).sum()
    assert baseline>0
    return baseline+z[:,I,J]+z[:,J,I]-z[:,I,I]-z[:,J,J]

def rms(item,orders):
    unit,arr=item
    return [float(Q(score(m,orders),unit*164*16))**.5 for m in arr]

def fmt(v):
    return f'{float(v):.14e}'

def main():
    assert __debug__ and sha256((HERE/'WeatherJoinLatePlan.md').read_bytes()).hexdigest()==PLAN
    record=data()
    print('source field check links storms min_gap main both coarse_R coarse_N swaps reverse ties first single_gap order')
    for source in ('residual','raw'):
        tables=build(record,source)
        for field,(unit,(a,b,_)) in tables.items():
            z=b-a
            total=unit*164*16
            changes=switches(z)
            for check,mask in zip(CHECKS,masks(tables,field),strict=True):
                rows=best(z,mask)
                eligible=mask[:,I,J]&mask[:,J,I]
                counts=mask.sum(axis=(1,2))-16
                vals=changes[eligible]
                r,s,_=rms(tables[field],rows)
                cr,cn=[rms(item,rows)[2] for item in tables.values()]
                first=gap='-'
                if len(vals):
                    i,j=np.argwhere(eligible&(changes==vals.min()))[0]
                    first=f'{i},{I[j]},{J[j]}'
                    gap=fmt(Q(vals.min(),total))
                print(source,field,check,counts.sum(),np.count_nonzero(counts),
                      fmt(Q(score(z,rows),total)),*map(fmt,[r,s,cr,cn]),
                      len(vals),(vals<0).sum(),(vals==0).sum(),first,gap,encode(rows))

if __name__=='__main__':
    main()
