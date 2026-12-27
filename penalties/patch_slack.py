"""Integer millisecond minimax crossing error on a common depth grid."""
from patch_guard import np,N,GRID,load_model,fixture,make,expand,groups
from cell import rates


def clocks(e):
    speed = rates(e)[0]
    assert (speed>0).all()
    t = (1600+GRID)*3.6/speed[:,None]
    held = 10*np.ceil(t/10)
    return np.minimum(np.stack([t,held]),11040)*1000, (t==11040).sum(), (held==11040).sum()


def solve(times,limit):
    need = np.full((3,N),11040001,int)
    for d in range(1,4):
        diff = (times[...,d:]-times[...,:-d]).max(axis=(0,1))
        need[d-1,:-d] = np.ceil(diff.round(7)).astype(int)
    def assignment(tol):
        right = np.minimum(limit,GRID+(need<=tol).sum(axis=0))
        assert (np.diff(right)>=0).all()
        return make(right)
    for bits in (11,12,13):
        lo,hi = -1,11040000
        if len(assignment(hi)[0])>2**bits:
            yield bits,'infeasible',len(assignment(hi)[0])
            continue
        while hi-lo>1:
            m = (hi+lo)//2
            if len(assignment(m)[0])<=2**bits:
                hi = m
            else:
                lo = m
        pair = assignment(hi)
        rep = expand(pair)
        assert abs(rep-GRID).max()<=3
        assert (limit[np.minimum(rep,GRID)]>=np.maximum(rep,GRID)).all()
        delta = abs(times-times[...,rep])
        s,j,i = np.unravel_index(delta.argmax(),delta.shape)
        error = delta[s,j,i]
        assert np.ceil(error.round(7))==hi
        yield bits,hi,len(pair[0]),len(assignment(lo)[0]) if hi else '-',i,rep[i],s,j,format(error,'.9f')


if __name__=='__main__':
    model = load_model()
    e = fixture(model)[2]
    assert (rates(e['cold'])[0]<0).all()
    t,a,b = clocks(e['thaw'])
    print('endpoint',a,b)
    minute = list(groups(model))[-1][-1][2]
    for label,times in [('continuous',t[:1]),('held',t[1:]),('joint',t)]:
        for mode,limit in [('free',np.full(N,N-1)),('minute',minute)]:
            for row in solve(times,limit):
                print(label,mode,*row)
