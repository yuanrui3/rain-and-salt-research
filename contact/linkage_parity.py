"""Coordinate parity and observable output agreement on a bounded grid."""
from linkage_code import HERE,sha256,c,np,prepare,limited,evaluate,count,outputs,accept,move_terms,TIMES

PLAN='e564fc51949e7e7fa722bf6cdcc2914522126c12cfbd920fe04b3a32e2fa3a2c'

def masks(bins,table):
    xy=c.f.XY
    same=np.zeros((221,221),bool)
    for g in bins:
        same[np.ix_(g,g)]=True
    delta=xy[:,None]-xy[None,:]
    d2=(delta**2).sum(axis=-1)
    parity=(delta.sum(axis=-1)%2==0)
    code=accept(outputs(table)['neural'],8)
    for radius in (1,2,4):
        base=same&(d2<=radius)
        yield radius,'none',base
        yield radius,'xy8',base&code
        yield radius,'sum',base&parity
        yield radius,'pair',base&((delta%2)==0).all(axis=-1)
        yield radius,'sum_xy8',base&parity&code

def optimize(bins,terms,allowed,radius,check=None):
    restricted=[]
    for g,(a,u) in zip(bins,terms,strict=True):
        penalty=1+2*len(g)*max(map(abs,a.flat))
        restricted.append((np.where(allowed[np.ix_(g,g)],a,penalty),u))
    value,ids=limited(bins,restricted,radius,check)
    assert allowed[np.arange(221),ids].all()
    assert value==evaluate(bins,terms,ids)
    return value,ids

def main():
    assert __debug__ and sha256((HERE/'LinkageParityPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    bins,costs=prepare(table)
    print('squared_limit tag links max_moved gap3 gap7 gap8')
    for r,label,allowed in masks(bins,table):
        _,ids=optimize(bins,move_terms(bins),allowed,r)
        gaps=[optimize(bins,costs[t],allowed,r)[0] for t in TIMES]
        print(r,label,allowed.sum()-221,count(ids),*(f'{float(v):.14e}' for v in gaps))

if __name__=='__main__':
    main()
