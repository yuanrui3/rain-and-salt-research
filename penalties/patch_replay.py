"""Snapshot quantization and physical reserve on the training fixture."""
from patch_shade import np,fixture,states,study,load_model,UV,PHASES,MODES,evaluate,P


def decode(z,bits,kind):
    out = z.copy()
    h,r = out.T
    if kind!='rime':
        h[:] = np.maximum(h,-1.6)
    def quant(x,b):
        d = (1<<b)-1
        return np.floor(x*d+.5)/d
    ice = h<0
    if kind in ('depth','both'):
        h[ice] = -1.6*quant(-h[ice]/1.6,bits)
    if kind in ('rime','both'):
        r[ice] = quant(r[ice],16-bits)
    r[h>=0] = 0.
    return out


def render(codes,mode,model):
    c,f = codes.T
    u = np.clip((c/255-.04)/.9,0,1)
    g = np.repeat(u*u*(3-2*u),P)
    uv = np.tile(UV,(len(f),1))
    table = np.stack([evaluate(uv,np.repeat(f/255,P),p,g,model,mode)
                      for p in PHASES],axis=1).reshape(len(f),-1,4)
    return np.floor(table*[127.5,127.5,127.5,255]+[128,128,128,.5]).astype(np.int16)


def compare(a,b,model):
    pair = np.stack((a,b))
    codes = study.SURFACE.packed(pair)[...,[0,2]].astype(int)
    delta = abs(codes[0]-codes[1])
    flags = (a[:,:,0]<0)!=(b[:,:,0]<0)
    bad = (delta>1).any(axis=2)
    summary = []
    for sl in (slice(0,1),slice(1,None)):
        summary.extend([*delta[sl].max(axis=(0,1)),bad[sl].any(axis=0).sum(),flags[sl].any(axis=0).sum()])
    cells,index = np.unique(codes[:,1:].reshape(-1,2),axis=0,return_inverse=True)
    index = index.reshape(2,184,len(a[0]))
    for mode in MODES:
        table = render(cells,mode,model)
        x,y = index
        active = x!=y
        high = np.zeros((len(a[0]),2),int)
        if active.any():
            v = abs(table[x[active]]-table[y[active]])
            peaks = np.column_stack((v[:,:,3].max(axis=1),v[:,:,:3].max(axis=(1,2))))
            np.maximum.at(high,np.where(active)[1],peaks)
        summary.extend([*high.max(axis=0),(high>1).any(axis=1).sum()])
    if bad[1:].any():
        i,j = np.argwhere(bad[1:])[0]
        t = i+1
        summary.extend([t,j,*(f'{x:.12f}' for x in pair[:,t,j].ravel()),*codes[:,t,j].ravel()])
    return summary


def replay(z,e,step):
    return np.concatenate((z[None],states(z,e,step)))


if __name__=='__main__':
    model = load_model()
    starts,_,events = fixture(model)
    print('starts',len(starts),(starts[:,0]<=-1.6).sum(),(starts[:,0]>=0).sum())
    for name,event in events.items():
        for step in (0,10):
            ref = replay(starts,event,step)
            for bits in (8,9):
                for kind in ('clip','rime','depth','both'):
                    candidate = replay(decode(starts,bits,kind),event,step)
                    print(name,step,bits,kind,*compare(ref,candidate,model))
