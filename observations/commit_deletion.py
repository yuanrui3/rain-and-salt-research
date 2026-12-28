"""Smallest scoring deletion that can break strict increase on a cube edge."""
from commit_edges import np,changes,counts,fixture,evaluate,HERE,sha256,BAND

PLAN='cb584985a6436b703ea62e430f2bcfd911fe6b55d6e19d392038a8013a3cf3af'

def cube(x):
    cols=[]
    keys=[]
    for j in range(8):
        off,d=changes(x,j)
        cols.append(d)
        keys.extend((j+1,int(i)) for i in off)
    return keys,np.concatenate(cols)

def summarize(x):
    n=x.shape[1]
    order=np.argsort(-x,axis=1,kind='stable')
    ranked=np.take_along_axis(x,order,axis=1)
    means=np.cumsum(ranked[:,::-1],axis=1)[:,::-1]/np.arange(n,0,-1)
    single=(x.sum(1)[:,None]-x)/(n-1)
    return order,means,single

def witness(means,negative):
    ok=(means< -BAND) if negative else (means<=BAND)
    ids=np.flatnonzero(ok.any(0))
    if not ids.size:
        return None
    k=int(ids[0])
    i=int(np.flatnonzero(ok[:,k]&(means[:,k]<=means[:,k].min()+1e-14))[0])
    return i,k

def report(scores,e):
    for duration in (64,128,0):
        label=duration or 'pooled'
        ids=np.flatnonzero(e[::2,2]==duration*60) if duration else np.arange(56)
        for c,channel in enumerate(('ice10','ice2')):
            keys,x=cube(scores[:,ids,c])
            order,means,single=summarize(x)
            assert means[:,0].min()>BAND
            print(label,channel,'single',*counts(single),int((single<=BAND).any(1).sum()),f'{single.min():.12f}')
            for negative,name in [(False,'break'),(True,'negative')]:
                item=witness(means,negative)
                if item is None:
                    print(label,channel,name,'none')
                    continue
                i,k=item
                drop=ids[order[i,:k]]
                print(label,channel,name,k,*keys[i],f'{means[:,k-1].min():.12f}',f'{means[i,k]:.12f}',
                      ','.join(map(str,sorted(drop))))

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'CommitDeletionPlan.md').read_bytes()).hexdigest()==PLAN
    args=fixture()
    report(evaluate(*args),args[1])
