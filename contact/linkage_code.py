"""Only two-second material outputs enter the linkage check."""
from linkage import HERE,sha256,c,np,prepare,limited,evaluate,count

PLAN='4762e6a86cd407fbad9d58ee9033e78685daa8bd643d547d7beeb1fdd4de1a6a'
BITS=(6,8,10,12,16,'exact')
TIMES=(3,7,8)

def outputs(table):
    states=np.stack([c.f.replay(False,contact,2,1)[0] for contact in (False,True)])
    values={m:c.render(states,m,table)[:,:,:2] for m in ('neural','table')}
    values['both']=np.concatenate(list(values.values()),axis=-1)
    return values

def encode(x,bits):
    if bits=='exact':
        return x
    return np.floor((np.clip(x,-1,1)+1)*((1<<bits)-1)/2+.5).astype(int)

def accept(x,bits):
    left,right=encode(x,bits)
    return (left[:,None,:]==right[None,:,:]).all(axis=2)

def geometry(bins):
    ok=np.zeros((221,221),bool)
    for g in bins:
        ok[np.ix_(g,g)]=True
    xy=c.f.XY
    return ok&(abs(xy[:,None]-xy[None,:]).sum(axis=-1)<=1)

def solve(bins,terms,allowed,visit=None):
    assert allowed.diagonal().all()
    constrained=[]
    for g,(a,u) in zip(bins,terms,strict=True):
        bound=2*len(g)*max(map(abs,a.flat))+1
        constrained.append((np.where(allowed[np.ix_(g,g)],a,bound),u))
    value,ids=limited(bins,constrained,1,visit)
    assert allowed[np.arange(221),ids].all()
    assert value==evaluate(bins,terms,ids)
    return value,ids

def move_terms(bins):
    return [(np.eye(len(g),dtype=object)-1,1) for g in bins]

def main():
    assert __debug__ and sha256((HERE/'LinkageCodePlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    data=outputs(table)
    bins,costs=prepare(table)
    base=geometry(bins)
    ids=list(map(int,(HERE/'linkage-swap.txt').read_text().splitlines()[-1].split()[-1].split(',')))
    print('method bits links sites max_moved rejected gap3 gap7 gap8')
    for method,bits in [('none',0)]+[(m,b) for m in data for b in BITS]:
        allowed=base if method=='none' else base&accept(data[method],bits)
        _,order=solve(bins,move_terms(bins),allowed)
        rejected=np.count_nonzero(~allowed[np.arange(221),ids])
        gaps=[solve(bins,costs[t],allowed)[0] for t in TIMES]
        print(method,bits,allowed.sum()-221,(allowed.sum(axis=1)>1).sum(),count(order),
              rejected,*(f'{float(v):.14e}' for v in gaps))

if __name__=='__main__':
    main()
