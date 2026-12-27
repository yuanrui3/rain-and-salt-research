"""A single upper depth cap across registered minute observations."""
from patch_reserve import np,fixture,load_model,states,study,render,MODES,RIME
from cell import rates


def inverse(y):
    return .5+np.sin(np.arcsin(2*np.clip(y,0,1)-1)/3)


def raw(z):
    def smooth(x):
        t = np.clip(x,0,1)
        return t*t*(3-2*t)
    x = -z[:,:,0]
    return np.stack([255*smooth(x/1.25),216.75*z[:,:,1]*smooth(x/1.6)],axis=-1)


def report(model,e,step,r):
    loss = np.arange(1,185)[:,None]*rates(e)[0]/60
    safe = int(np.ceil(1600+max(0.,loss.max())*1000))
    def run(mm):
        z = states(np.tile([-mm/1000,r],(len(e),1)),e,step)
        assert (z[:,:,0]<0).all()
        value = raw(z)
        codes = study.SURFACE.packed(z)[...,[0,2]].astype(int)
        np.testing.assert_array_equal(codes,np.floor(value+.5))
        return value,codes
    target,ref = run(safe+1000)
    np.testing.assert_array_equal(run(safe)[1],ref)
    for tol in (0,1):
        need = ref-tol-.5
        ratio = np.divide(need,target,out=np.zeros_like(target),where=need>0)
        depth = inverse(ratio)*[1.25,1.6]
        cap = max(1600,int(np.ceil(1000*(loss+depth.max(axis=2)).max())))
        value,codes = run(cap)
        delta = ref-codes
        assert cap<=safe and delta.min()>=0 and delta.max()<=tol
        margins = [target,value]
        witness = [-1]*6
        if cap>1600:
            prev,prior = run(cap-1)
            margins.append(prev)
            t,j = np.argwhere((ref-prior>tol).any(axis=2))[0]
            witness = [t+1,j,*ref[t,j],*prior[t,j]]
        m = min(abs(a+.5-np.round(a+.5)).min() for a in margins)
        assert m>1e-10
        cells,index = np.unique(np.stack([ref,codes]).reshape(-1,2),axis=0,return_inverse=True)
        x,y = index.reshape(2,-1)
        peaks = []
        for mode in MODES:
            table = render(cells,mode,model)
            v = abs(table[x]-table[y])
            peaks.extend([v[:,:,3].max(),v[:,:,:3].max()])
        yield tol,safe,cap,*delta.max(axis=(0,1)),*peaks,*witness,f'{m:.7e}'


if __name__=='__main__':
    model = load_model()
    _,_,events = fixture(model)
    for name,e in events.items():
        for step in (0,10):
            for r in RIME:
                for row in report(model,e,step,r):
                    print(name,step,r,*row)
