"""Fixed predictions scored against continuous state and moving target intervals."""
from reader_reference_cross import obs,build,score,coverage,SURFACE,sha256,HERE,np,label,METHODS
from reader_projection import cases,fmt,F

PLAN='8340443fcf787a0e1e62a1785faccce7e3b07a20166a3ed60b8b54c823deabeb'

def gap(pair,t):
    return sum(abs(b-t)-abs(a-t) for a,b,_,_ in pair)/2

def extrema(pair):
    (_,_,x,y),(_,_,u,v)=pair
    assert x==u and y==v
    lo,hi=sorted((x,y))
    knots={lo,hi}
    knots.update(p for row in pair for p in row[:2] if lo<p<hi)
    results=[(gap(pair,t),t) for t in knots]
    return min(results),max(results)

def bounds(rows):
    assert len(rows)>0 and len(rows)%2==0
    pairs=[rows[i:i+2] for i in range(0,len(rows),2)]
    n=len(pairs)
    result=[extrema(pair) for pair in pairs]
    low,high=[sum(r[j][0] for r in result)/n for j in (0,1)]
    mid=sum(gap(pair,pair[0][3]) for pair in pairs)/n
    radius=2*sum(abs(pair[0][2]-pair[0][3]) for pair in pairs)/n
    assert mid-radius<=low<=mid<=high<=mid+radius
    return (mid-radius,low,high,mid+radius),result

def continuous():
    events,h,targets,pred=build()
    # The generator includes a fifth event beyond the scored endpoint.
    assert events.shape==(328,5,11)
    events=events[:,:4]
    start=h[10,10][:,0]
    for dt in (10,2):
        np.testing.assert_array_equal(obs.pond.rollout(start,events,obs.solver(dt)),h[dt,dt])
    path=obs.pond.rollout(start,events,obs.solver(0))
    split=obs.pond.rollout(start,events,obs.solver(0),8)
    np.testing.assert_allclose(split,path,atol=1e-10,rtol=0)
    targets[0,0]=path[:,-1].reshape(164,2,2)
    return events,path,targets,pred

def main():
    assert __debug__ and sha256((HERE/'ReferenceLimitPlan.md').read_bytes()).hexdigest()==PLAN
    _,_,t,p=continuous()
    _,err=score(t,p)
    def diff(k):
        return err[k]['both']-err[k]['main']
    def line(*vals):
        return ' '.join(map(fmt,vals))
    print('method thickness_mm rough normal')
    for name in METHODS:
        print(name,line(*err[0,0][name].mean(0)))
    print('higher_minus_lower',line(*diff((0,0)).mean(0)))
    packed=SURFACE.packed(t[0,0])
    for step in (10,2):
        key=(step,step)
        r=SURFACE.packed(t[key])
        print('step',step,'changed_coverage_gate_frost',int((r[...,0]!=packed[...,0]).sum()),
              int((coverage(r)!=coverage(packed)).sum()),int((r[...,2]!=packed[...,2]).sum()))
        print('step',step,'changed_preference',*(label(diff(key))!=label(diff((0,0)))).sum(0))
        rows=cases({(10,10):t[key],(2,2):t[0,0]},p)
        limits,_=bounds(rows)
        print('step',step,'loose_min exact_min exact_max loose_max',line(*limits))
    contrasts={i:np.subtract(*SURFACE.mm(t[i,i]).T) for i in (0,2,10)}
    outside=np.logical_or(contrasts[0]<np.minimum(contrasts[2],contrasts[10]),
                          contrasts[0]>np.maximum(contrasts[2],contrasts[10]))
    print('outside_discrete_span_binary64',outside.sum())
    print('outside_by_over_1e-9',np.sum(outside&(np.minimum(abs(contrasts[0]-contrasts[2]),
                                                          abs(contrasts[0]-contrasts[10]))>1e-9)))

if __name__=='__main__':
    main()
