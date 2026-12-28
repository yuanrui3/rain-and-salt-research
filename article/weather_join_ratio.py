"""Fractional assignment on the same binary64 costs as the squared-gap test."""
from weather_join import HERE,sha256,data,matrix,assign,FIELDS,METHODS,Q,measure

PLAN='26a6b7a7fa175f796037129c573b22354a7bfe4138db399c11bd1372b0a4153e'

def integers(tables):
    unit=max(float(x).as_integer_ratio()[1] for a in tables[:2] for x in a.flat)
    return unit,[[[int(float(x)*unit) for x in row] for row in a] for a in tables[:2]]

def optimize(a,b,sign):
    def ratio(ids):
        return Q(sum(row[j] for row,j in zip(b,ids)),sum(row[j] for row,j in zip(a,ids)))
    current=ratio(list(range(len(a))))
    for step in range(1,101):
        p,q=current.as_integer_ratio()
        costs=[[sign*(q*y-p*x) for x,y in zip(row,col)] for row,col in zip(a,b)]
        ids,u,v=assign(costs)
        next_value=ratio(ids)
        if sum(u)+sum(v)==0:
            assert next_value==current
            return step,current,ids,u,v
        assert sign*(next_value-current)<0
        current=next_value
    return None

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'WeatherJoinRatioPlan.md').read_bytes()).hexdigest()==PLAN
    predictions=data()
    print('field choice steps moved denominator_floor main both percent ratio order')
    for field,select in FIELDS.items():
        tables=[matrix(predictions[m][0][...,select]) for m in METHODS]
        unit,(a,b)=integers(tables)
        _,x,y=assign(a)
        floor=Q(sum(x)+sum(y),unit*164*16)
        assert floor>0
        for label,sign in [('min',1),('max',-1)]:
            result=optimize(a,b,sign)
            if result is None:
                print(field,label,'open')
                continue
            steps,value,ids,_,_=result
            _,r,s,_,change=measure(tables,ids)
            print(field,label,steps,sum(i!=j for i,j in enumerate(ids)),
                  *(f'{float(v):.14e}' for v in [floor,r,s,change]),value,','.join(map(str,ids)))
