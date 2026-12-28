"""Bounded offsets on the check alone, with one reading per branch and site."""
from linkage_tolerance import HERE,sha256,np,c,prepare,outputs,encode,differences,RADII,TIMES,evaluate,EPS

PLAN='28db4c57bfef2f7017a11b37fd384d8cce63e0deca186236a40ab91f50e1d8c0'

def acceptance(x,b):
    low=np.maximum(0,x-b)
    high=np.minimum(255,x+b)
    tolerance=int(max((high[0]-low[1]).max(),(high[1]-low[0]).max()))
    distance=np.maximum(low[0,:,None]-high[1,None,:],low[1,None,:]-high[0,:,None])
    return tolerance,(distance<=tolerance).all(axis=2)

def adjust(x,ids,b,q):
    a=x[0]
    z=x[1,ids]
    delta=a-z
    need=np.maximum(abs(delta)-q,0)
    first=np.minimum(need,b)
    left=np.where(delta>0,-first,need-first)
    right=np.where(delta<0,-first,need-first)
    out=x.copy()
    out[0]+=left
    out[1,ids]+=right
    assert abs(out-x).max()<=b and out.min()>=0 and out.max()<=255
    assert abs(out[0]-out[1,ids]).max()<=q
    return out

def records():
    rows={}
    for text in (HERE/'linkage-tolerance.txt').read_text().splitlines()[1:]:
        r,t,_,_,q,*rest=text.split()
        rows[int(r),t]=(int(q),list(map(int,rest[-1].split(','))))
    for text in (HERE/'linkage-joint-code.txt').read_text().splitlines()[1:]:
        r,lo,q,*rest=text.split()
        if rest[-2]=='win':
            assert lo==q
            rows[int(r),'joint']=(int(q),list(map(int,rest[-1].split(','))))
    return rows

if __name__=='__main__':
    # Restore the original single trailing space on line five for the frozen plan hash.
    assert __debug__ and sha256((HERE/'LinkageNoisePlan.md').read_bytes().replace(b'thresholds.\n',b'thresholds. \n')).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    bins,costs=prepare(table)
    x=encode(outputs(table)['neural'],8)
    rows=records()
    print('b r2 tolerance equivalent target verdict max_offset changed max_difference')
    for b in (0,1,2):
        q,possible=acceptance(x,b)
        for r in RADII:
            delta=differences(table,bins,r)
            ok=(delta<256)&possible
            assert np.array_equal(ok,delta<=q+2*b)
            for tag in ('3','7','8','joint'):
                threshold,ids=rows[r,tag]
                print(b,r,q,q+2*b,tag,end=' ')
                if q+2*b<threshold:
                    print('excluded - - -')
                    continue
                assert ok[np.arange(221),ids].all()
                assert all(evaluate(bins,costs[t],ids)>EPS for t in (TIMES if tag=='joint' else (int(tag),)))
                y=adjust(x,ids,b,q)
                print('possible',abs(x-y).max(),np.count_nonzero(x!=y),abs(y[0]-y[1,ids]).max())
