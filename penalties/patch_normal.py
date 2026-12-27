"""Exact normal and joint signatures, and deviations at fixed roughness restarts."""
import numpy as np
from patch_bits import family,trajectory,fixture,states,load_model,MODES,study,N,P,UV,evaluate,rates
from patch_restart import cover


def forecast(q,e,grid):
    z = states(q[None],e[None],0)[:,0]
    signals = study.SURFACE.packed(z)
    u = np.clip((signals[:,0]/255-.04)/.90,0.,1.)
    gate = u*u*(3-2*u)
    if len(grid)==1:
        return signals[None,:,2],gate
    p = np.repeat(z[None],len(grid),axis=0)
    _,_,target,rate = rates(e[None])
    p[:,:,1] = grid[:,None]+(target-grid[:,None])*(-np.expm1(-rate*np.arange(1,185)/60))
    return study.SURFACE.packed(p)[:,:,2],gate


def material(mode,g,model):
    uv = np.tile(UV,(N,1))
    f = np.repeat(np.arange(N)/255,P)
    tables = [evaluate(uv,f,100,x,model,mode).reshape(N,P,4) for x in np.unique(g)]
    return np.stack(tables)[np.unique(g,return_inverse=True)[1]]


def ids(x):
    return np.unique(x.reshape(len(x),-1),axis=0,return_inverse=True)[1].reshape(-1)


def summarize(q,e,model):
    grid = family(q)
    raw,gate = forecast(q,e,grid)
    rows,y = trajectory(q,e,grid,model)
    np.testing.assert_array_equal(rows,np.r_[0,1+np.flatnonzero(np.diff(raw,axis=0).any(axis=1))])
    codes = raw[rows]
    reps = np.empty((2,len(rows)),int)
    for t in (0,1):
        for i,j,k in cover(y,t):
            reps[t,i:k+1] = j
    labels = []
    nonmono = False
    stats = np.zeros((2,2,2))
    for m,mode in enumerate(MODES):
        table = material(mode,gate,model)
        qn = np.floor(127.5*(table[:,:,:,:3]+1)+.5).astype(np.int16)
        for minute,c in enumerate(codes.T):
            levels = np.unique(c)
            if len(levels)==1:
                continue
            local = qn[minute,levels]
            delta = np.diff(local,axis=0)
            nonmono |= bool(((delta.min(axis=0)<0)&(delta.max(axis=0)>0)).any())
            lut = ids(local)
            if lut.max():
                labels.append(lut[np.searchsorted(levels,c)].astype(np.uint8))
            for t in (0,1):
                pair = np.unique(c.astype(int)*N+c[reps[t]])
                a,b = divmod(pair,N)
                d = abs(qn[minute,a]-qn[minute,b]).max()
                diff = table[minute,a,:,:3]-table[minute,b,:,:3]
                chord = np.sqrt((diff*diff).sum(axis=2).max())
                stats[t,m] = np.maximum(stats[t,m],[d,np.degrees(2*np.arcsin(chord/2))])
    normal = ids(np.column_stack(labels)) if labels else np.zeros(len(rows),int)
    rough = np.cumsum(np.r_[0,np.any(y[1:]!=y[:-1],axis=1)])
    joint = ids(np.column_stack((rough,normal)))
    return [int(x.max()+1) for x in (rough,normal,joint)],nonmono,stats


def main():
    model = load_model()
    z,_,events = fixture(model)
    groups,flags,stats = zip(*(summarize(q,e,model) for q,e in zip(z,events['cold'])))
    for name,col in zip(('rough','normal','joint'),zip(*groups)):
        print(name,min(col),np.median(col),max(col),(max(col)-1).bit_length())
    print('increase',sum(j>r for r,n,j in groups),sum((j-1).bit_length()>(r-1).bit_length() for r,n,j in groups),'nonmonotone',sum(flags))
    for t in (0,1):
        for i,mode in enumerate(MODES):
            d,a = np.array(stats)[:,t,i].T
            print(t,mode,sum(d>0),int(max(d)),f'{max(a):.10f}',sum(a>1e-8))


if __name__=='__main__':
    main()
