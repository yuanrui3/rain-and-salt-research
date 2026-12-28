"""Audit legal-edge certificates, successor thresholds and pooled precision tests."""
from weather_join_floor import HERE,sha256,data,build,common,Q,N,np,fmt,PLAN
from test_weather_join_late import check_optimum,contrasts,decode,total,FIELDS

assert __debug__ and sha256((HERE/'WeatherJoinFloorPlan.md').read_bytes()).hexdigest()==PLAN
def main():
    inputs=data()
    lines=iter((HERE/'weather-join-floor.txt').read_text().splitlines()[1:])
    for source in ['residual','raw']:
        u,raw,coarse,weights=common(build(inputs,source))
        link_costs=sorted(set(weights.flat))
        replay=[contrasts(inputs['coarse'],source,s) for s in FIELDS.values()]
        for name,(a,b,_) in raw.items():
            z=b-a
            prev=None
            hit=None
            row=next(lines).split()
            while row[0]!='summary':
                assert row[:2]==[source,name]
                threshold=Q(row[3])*u
                assert threshold.denominator==1
                index=link_costs.index(int(threshold))
                order=decode(row[-1])
                check_optimum(z,weights<=threshold,order)
                gap=Q(total(z,order),u*N)
                assert fmt(gap)==row[4]
                pooled=[Q(total(t,order),N*u) for t in coarse]
                for j,v in enumerate(replay):
                    val=np.sqrt(np.mean(np.sum(v[np.arange(164)[:,None],np.arange(16),order]**2,axis=-1)))
                    assert abs(val-float(row[5+j]))<1e-12 and abs(val-float(pooled[j])**.5)<1e-12
                if row[2]=='before':
                    assert gap>=0
                    prev=index
                else:
                    assert row[2]=='first' and gap<0 and index==prev+1
                    hit=Q(threshold,N*u),max(pooled)
                row=next(lines).split()
            baseline=sum(m.trace() for m in z)
            swaps=[]
            for h,m in enumerate(z):
                for i in range(16):
                    for j in range(i):
                        if baseline+m[i,j]+m[j,i]-m[i,i]-m[j,j]<0:
                            swaps.append((max(Q(t[h,i,j]+t[h,j,i],N*u) for t in coarse),h,j,i))
            if hit is None:
                assert not swaps and prev==len(link_costs)-1 and row[-1]=='impossible'
                continue
            low,high=hit
            if swaps:
                candidate,*where=min(swaps)
                assert row[-2]==','.join(map(str,where))
                high=min(high,candidate)
            else:
                assert row[-2]=='-'
            assert row[3:5]==[fmt(float(v)**.5) for v in (low,high)]
            for n,code in zip(range(2,12),row[-1],strict=True):
                assert code==('E' if 4*10**(2*n)*low>=1 else 'P' if 4*10**(2*n)*high<1 else '?')
            assert row[-1][-1]=='E'
    assert not list(lines)

if __name__=='__main__':
    main()
