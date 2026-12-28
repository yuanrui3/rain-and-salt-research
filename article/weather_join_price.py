"""Pooled coarse-control bounds by priced assignments."""
from weather_join_floor import HERE,sha256,data,build,common,Q,N,fmt,best,score,encode

PLAN='3e4a1587d294018db8f5fe7d3da36e2cefda21af31f94238fe9f67e11f1a968b'
CASES=[('residual','normal',5),('raw','rough',3)]

def search(unit,z,coarse,weights,d):
    limit=Q(N*unit,4*100**d)
    mask=weights<limit
    rough,normal=coarse
    attempts=0
    for name,term,divisor in [('R',rough,1),('N',normal,1),('mean',rough+normal,2)]:
        for k in range(-20,21):
            attempts+=1
            price=Q(2)**k
            x,y=(price/divisor).as_integer_ratio()
            matrix=z*y+x*term
            order=best(matrix,mask)
            value=Q(score(matrix,order),y)
            gap=score(z,order)
            r,n=[score(m,order) for m in coarse]
            result='excluded' if value>=price*limit else 'possible' if gap<0 and max(r,n)<limit else 'open'
            if result!='open':
                return result,attempts,name,price,value,gap,r,n,order
    return result,attempts,name,price,value,gap,r,n,order

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'WeatherJoinPricePlan.md').read_bytes()).hexdigest()==PLAN
    captures=data()
    print('source channel digits result attempts cost price minimum total_gap coarse_R coarse_N order')
    for source,field,d in CASES:
        unit,tables,coarse,weights=common(build(captures,source))
        a,b,_=tables[field]
        result,attempts,name,price,value,gap,r,n,order=search(unit,b-a,coarse,weights,d)
        print(source,field,d,result,attempts,name,price,value/unit,Q(gap,unit),
              *(fmt(float(Q(t,unit*N))**.5) for t in (r,n)),encode(order))
