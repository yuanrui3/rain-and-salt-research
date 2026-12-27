"""Inverse thresholds, a common depth record and a forward interval cover."""
from patch_cap import fixture,load_model,states,rates,inverse,np,RIME

N = 11017
GRID = np.arange(N)


def constraints(e,step,r):
    loss = np.arange(1,185)[:,None]*rates(e)[0]/60
    z = states(np.tile([-20.,r],(len(e),1)),e,step)
    assert (z[:,:,0]<0).all()
    right = np.full((3,N),N-1,int)
    def apply(row,first,last):
        use = (first>0)&(last<N)
        np.minimum.at(right[row],first[use]-1,last[use]-1)
    flag = np.floor(1000*loss-1600).astype(int)+1
    assert (abs(loss*1000-np.rint(loss*1000))>1e-8).all()
    apply(2,flag,flag)
    for scale,amp in ((1.25,np.full_like(loss,255.)),(1.6,216.75*z[:,:,1])):
        level = np.arange(255)+.5
        y = level/np.maximum(amp[:,:,None],1e-15)
        cut = 1000*(loss[:,:,None]+scale*inverse(y))-1600
        active = (y<=1)&(cut>=0)&(cut<N)
        if active.any():
            assert abs(cut[active]-np.rint(cut[active])).min()>1e-9
        idx = np.where(y<=1,np.ceil(cut).astype(int),N)
        apply(0,idx,idx)
        apply(1,idx[:,:,:-1],idx[:,:,1:])
    return np.minimum.accumulate(right[:,::-1],axis=1)[:,::-1]


def cover(right):
    a = 0
    cells = 0
    while a<N:
        centre = right[a]
        assert centre>=a and right[centre]>=centre
        a = right[centre]+1
        cells += 1
    for bits in range(1,15):
        k = 2**bits-1
        centres = (2*np.arange(k+1)*(N-1)+k)//(2*k)
        mid = (centres[1:]+centres[:-1]+1)//2
        chosen = centres[np.searchsorted(mid,GRID,side='right')]
        if np.all(right[np.minimum(chosen,GRID)]>=np.maximum(chosen,GRID)):
            return cells,(cells-1).bit_length(),bits
    raise AssertionError


def groups(model):
    _,_,events = fixture(model)
    combined = np.full((3,N),N-1,int)
    for step in (0,10):
        for r in RIME:
            cold = constraints(events['cold'],step,r)
            assert (cold==N-1).all()
            yield 'cold',step,r,cold
            both = np.minimum(cold,constraints(events['thaw'],step,r))
            combined = np.minimum(combined,both)
            yield 'both',step,r,both
    yield 'joint',-1,-1,combined


if __name__=='__main__':
    for name,step,r,(zero,one,flag) in groups(load_model()):
        for label,x in [('exact',zero),('one',one),('flag',flag),
                        ('exact_flag',np.minimum(zero,flag)),('one_flag',np.minimum(one,flag))]:
            print(name,step,r,label,*cover(x))
