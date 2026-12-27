"""Two-event threshold probe for the synthetic continuous cell."""
from patch_shade import load_model,np,study,PHASES,MODES,evaluate,UV
from cell import advance,rates


def event(speed,n):
    e = np.array([0.,1.,3600/n,0.,0.,0.,.5,4.,0.,0.,0.])
    a = rates(e[None])[0][0]
    e[3] = 1.
    e[3] = (speed-a)/(rates(e[None])[0][0]-a)
    flux,_,deposit,_ = rates(e[None])
    assert abs(flux[0]-speed)<1e-14 and deposit[0]==0
    return e


def trace(speed,n):
    eps = 10.**(-np.arange(2.,9.))
    h = np.r_[-1+eps,-1-eps,-1.]
    z = np.column_stack([h,np.ones_like(h)])
    history = [z]
    for power in (speed,-2.):
        e = np.tile(event(power,n),(len(z),1))
        for _ in range(n):
            z = advance(z,e,0)
        history.append(z)
    return np.stack(history)


def shading(pair,model,mode):
    assert (pair[:,0]==255).all()
    peaks = np.zeros(3)
    for phase in PHASES:
        a,b = [evaluate(UV,f/255,phase,1.,model,mode) for f in pair[:,1]]
        def rounded(z):
            return np.floor(z*[127.5,127.5,127.5,255]+[128,128,128,.5])
        diff = abs(rounded(a)-rounded(b))
        chord = np.linalg.norm(a[:,:3]-b[:,:3],axis=1).max()
        peaks = np.maximum(peaks,[diff[:,3].max(),diff[:,:3].max(),np.degrees(2*np.arcsin(chord/2))])
    return int(peaks[0]),int(peaks[1]),f'{peaks[2]:.10f}'


def main():
    model = load_model()
    for speed in (.98,1.,1.02):
        for n in (1,60):
            z = trace(speed,n)
            packed = study.SURFACE.packed(z).astype(int)[:,:,[0,2]]
            print('switch',speed,n,f'{event(speed,n)[3]:.10f}',f'{event(-2.,n)[3]:.10f}',
                  f'{z[1,-1,0]:.8e}',int(z[1,-1,0]<0),f'{z[1,-1,1]:.10f}',*packed[2,-1])
            for i in range(7):
                ids = [i,i+7]
                stage = z[1,ids]
                gap = abs(packed[:,i]-packed[:,i+7]).ravel()
                values = [v for m in MODES for v in shading(packed[2,ids],model,m)]
                print(i+2,*gap,*(stage[:,0]<0).astype(int),*(f'{r:.10f}' for r in stage[:,1]),*values)


if __name__=='__main__':
    main()
