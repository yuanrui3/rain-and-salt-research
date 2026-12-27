"""Count messages for a scalar threshold queried after saving."""
from patch_reset import np,event,load_model,evaluate,UV,MODES


def surviving(v):
    temp = np.array([event(x,1)[3] for x in v])
    return np.floor(.5+216.75*np.exp(-.46-.12*temp)).astype(int)


def separation(model,mode,low,high):
    def value(f):
        rough = evaluate(UV[:1],f/255,100,1.,model,mode)[0,3]
        return int(.5+255*rough)
    return min(abs(value(f)-value(0)) for f in range(low,high+1))


def count(m):
    # Depth and queries share integer units of 1/(50 L).
    L = m-1
    depth = 49*L+2*np.arange(m)
    q = depth[:-1]+1
    truth = depth[:,None]>q
    f = surviving(q/(50*L))
    def row(method,n,mixed,pred,request):
        wrong = pred!=truth
        span = int((mixed*f).max(initial=0))
        return method,n,int(mixed.sum()),span,int(wrong.sum()),int((wrong*f).max()),int(request.sum())
    empty = np.zeros((1,L),bool)
    yield row('exact',m,empty,truth,empty)
    index = np.arange(m)[:,None]
    yield row('index',m,empty,index>np.arange(L),empty)
    yield row('aware',2,empty,truth.copy(),np.ones_like(truth))
    for bits in (8,9):
        d = 2**bits-1
        code = (depth*d+40*L)//(80*L)
        unique,start,inverse = np.unique(code,return_index=True,return_inverse=True)
        end = np.r_[start[1:]-1,m-1]
        mixed = truth[start]!=truth[end]
        guess = code[:,None]*(80*L)>q*d
        yield row(str(bits),len(unique),mixed,guess,empty)
        discrete = mixed[inverse.ravel()]
        lo = (2*code[:,None]-1)*(40*L)
        hi = lo+80*L
        continuous = (lo<=q*d)&(hi>q*d)
        assert np.all(~discrete|continuous)
        for name,ask in [('grid',discrete),('interval',continuous)]:
            yield row(str(bits)+'-'+name,len(unique),empty,np.where(ask,truth,guess),ask)


if __name__=='__main__':
    model = load_model()
    low,high = sorted(surviving([.98,1.02]))
    print('range',low,high,*(separation(model,mode,low,high) for mode in MODES))
    for m in (4,16,64,256,1024):
        for values in count(m):
            print(m,m-1,*values)
