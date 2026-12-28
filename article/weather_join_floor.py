"""A necessary link bound and sufficient whole-order witnesses at decimal precision."""
from weather_join_late import HERE,sha256,np,data,build,best,switches,Q,I,J,fmt,score,encode

PLAN='0cc7e6caaaf32119a0c999d46642dd225c0c67f824fbbfe1988eaaa83e3421a4'
N=164*16

def common(tables):
    unit=max(u for u,_ in tables.values())
    raw={k:[a*(unit//u) for a in arrays] for k,(u,arrays) in tables.items()}
    coarse=[raw[k][2] for k in ('rough','normal')]
    return unit,raw,coarse,np.maximum(*coarse)

def find(z,weights):
    costs=sorted(set(weights.flat))
    assert costs[0]==0
    def probe(i):
        order=best(z,weights<=costs[i])
        return costs[i],score(z,order),order
    lo,hi=0,len(costs)-1
    left=probe(lo)
    assert left[1]>0
    right=probe(hi)
    if right[1]>=0:
        return right,None
    while hi-lo>1:
        k=(lo+hi)//2
        trial=probe(k)
        if trial[1]<0:
            hi,right=k,trial
        else:
            lo,left=k,trial
    return left,right

def single(z,coarse):
    hits=np.argwhere(switches(z)<0)
    return min(((max(t[h,I[j],J[j]]+t[h,J[j],I[j]] for t in coarse),int(h),int(I[j]),int(J[j]))
                for h,j in hits),default=None)

def decisions(lower,upper):
    return ''.join('E' if lower>=Q(1,4*100**n) else 'P' if upper<Q(1,4*100**n) else '?'
                   for n in range(2,12))

def main():
    assert __debug__ and sha256((HERE/'WeatherJoinFloorPlan.md').read_bytes()).hexdigest()==PLAN
    capture=data()
    print('source field boundary link_cost gap coarse_R coarse_N order')
    for source in ('residual','raw'):
        unit,raw,coarse,weights=common(build(capture,source))
        for field,(a,b,_) in raw.items():
            z=b-a
            left,right=find(z,weights)
            for label,row in [('before',left),('first',right)]:
                if row is None:
                    continue
                v,g,ids=row
                pools=[score(t,ids) for t in coarse]
                print(source,field,label,Q(v,unit),fmt(Q(g,N*unit)),
                      *(fmt(float(Q(t,N*unit))**.5) for t in pools),encode(ids))
            swap=single(z,coarse)
            if right is None:
                assert swap is None
                print('summary',source,field,'impossible')
                continue
            lower=Q(right[0],N*unit)
            upper=Q(min(max(pools),swap[0] if swap else max(pools)),N*unit)
            assert lower<=upper
            print('summary',source,field,fmt(float(lower)**.5),fmt(float(upper)**.5),
                  ','.join(map(str,swap[1:])) if swap else '-',decisions(lower,upper))

if __name__=='__main__':
    main()
