"""First admitted component difference causing a strict reversal."""
from linkage_parity import HERE,sha256,c,np,prepare,outputs,optimize,evaluate,TIMES
from linkage_code import encode
from registration_rank import EPS

PLAN='07a0efadac9232cba41a1226733dade1a77d93b4bf1102ad5bc164b7c7d3ec3b'
RADII=(1,2,4,400)

def differences(table,bins,r):
    x,y=encode(outputs(table)['neural'],8)
    diff=np.abs(x[:,None]-y[None,:]).max(axis=2)
    xy=c.f.XY
    dist=((xy[:,None]-xy[None,:])**2).sum(axis=2)
    same=np.zeros_like(dist,bool)
    for g in bins:
        same[np.ix_(g,g)]=True
    return np.where(same&(dist<=r),diff,256)

def crossing(bins,terms,diff,r):
    memo={}
    def test(q):
        if q not in memo:
            memo[q]=optimize(bins,terms,diff<=q,r)
        return memo[q][0]>EPS
    low,high=-1,255
    wins=test(high)
    if test(0):
        high=0
    elif wins:
        low=0
        while low+1<high:
            mid=(low+high)//2
            if test(mid):
                high=mid
            else:
                low=mid
    for i,j in zip(sorted(memo),sorted(memo)[1:]):
        assert memo[i][0]<=memo[j][0]
    return (high if wins else None),memo

def fmt(v):
    return f'{float(v):.14e}'

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'LinkageTolerancePlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    bins,costs=prepare(table)
    print('r2 time zero unrestricted first previous_gap first_gap previous_links first_links wins order')
    for r in RADII:
        diff=differences(table,bins,r)
        for t in TIMES:
            q,memo=crossing(bins,costs[t],diff,r)
            print(r,t,fmt(memo[0][0]),fmt(memo[255][0]),end=' ')
            if q is None:
                print('impossible')
                continue
            value,ids=memo[q]
            wins=sum(evaluate(bins,costs[s],ids)>EPS for s in TIMES)
            print(q,fmt(memo[q-1][0]) if q else '-',fmt(value),
                  (diff<q).sum()-221 if q else '-',(diff<=q).sum()-221,wins,
                  ','.join(map(str,ids)))
