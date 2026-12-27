"""Off-minute input and material violations on the fixed restart grid."""
from patch_silent import assignments,N,fixture,load_model,rates,np
from patch_replay import render,MODES


def observations(e,step,r,decoded):
    power,_,target,k = rates(e)
    stride = step or 1
    ticks = np.arange(0,11041,stride)
    keep = np.flatnonzero(abs(np.arange(N)-decoded)>3)
    depths = np.column_stack((1600+keep,1600+decoded[keep]))/1000
    ends = depths.max(axis=1)
    starts = depths.min(axis=1)-1.6
    records = []
    for j,v in enumerate(power):
        if v<=0:
            assert v<0
            continue
        loss = ticks*v/3600
        a = np.searchsorted(loss,starts,side='left')
        b = np.searchsorted(loss,ends,side='right')
        count = b-a
        i = np.repeat(np.arange(len(keep)),count)
        if not len(i):
            continue
        t = np.arange(len(i))+np.repeat(b-np.cumsum(count),count)
        x = depths[i]-loss[t,None]
        if step:
            decay = (1-k[j]*step/3600)**t
        else:
            decay = np.exp(-k[j]*ticks[t]/3600)
        frost = target[j]+(r-target[j])*decay
        def s(x):
            u = np.clip(x,0,1)
            return u*u*(3-2*u)
        c = np.floor(.5+255*s(x/1.25)).astype(int)
        f = np.floor(.5+216.75*frost[:,None]*s(x/1.6)).astype(int)
        bad = (abs(c[:,0]-c[:,1])>1)|(abs(f[:,0]-f[:,1])>1)
        if bad.any():
            assert not (ticks[t[bad]]%60==0).any()
            records.append(np.column_stack((ticks[t[bad]],keep[i[bad]],np.full(bad.sum(),j),
                                            c[bad,0],f[bad,0],c[bad,1],f[bad,1])))
    return np.concatenate(records) if records else np.empty((0,7),int)


def stats(data,values):
    mask = (values>1).any(axis=1)
    rows = data[mask]
    if not len(rows):
        return [0,0,1,1,*([-1]*7)]
    first = np.lexsort((rows[:,2],rows[:,1],rows[:,0]))[0]
    return [len(np.unique(rows[:,1])),len(np.unique(rows[:,1:3],axis=0)),
            *np.maximum(1,values.max(axis=0)),*rows[first]]


def summary(model,data):
    yield 'input',stats(data,abs(data[:,3:5]-data[:,5:7]))
    for mode in MODES:
        if len(data):
            pairs,index = np.unique(data[:,3:],axis=0,return_inverse=True)
            cells,ids = np.unique(pairs.reshape(-1,2),axis=0,return_inverse=True)
            table = render(cells,mode,model)
            a,b = ids.reshape(-1,2).T
            d = abs(table[a]-table[b])
            values = np.column_stack((d[:,:,3].max(axis=1),d[:,:,:3].max(axis=(1,2))))[index.ravel()]
        else:
            values = np.empty((0,2),int)
        yield mode,stats(data,values)


if __name__=='__main__':
    model = load_model()
    decoded = assignments()
    for name,e in fixture(model)[2].items():
        for step in (0,10):
            for r in (0.,.5,1.):
                for mode,row in summary(model,observations(e,step,r,decoded)):
                    print(name,step,r,mode,*row)
