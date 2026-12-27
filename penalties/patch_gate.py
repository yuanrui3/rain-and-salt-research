"""Uniform adjacent-code bounds on a registered patch."""
from patch_shade import MODES,PHASES,N,P,UV,np,load_model,evaluate


def direct(model,mode,phase,g):
    return evaluate(np.tile(UV,(N,1)),np.repeat(np.arange(N)/255,P),
                    phase,g,model,mode).reshape(N,P,4)


def coefficients(model,mode,phase):
    z = direct(model,mode,phase,1.)
    assert (z[:,:,2]>0).all() and (.04<z[:,:,3]).all() and (z[:,:,3]<1).all()
    return z[:,:,:2]/z[:,:,2:3],z[:,:,3]-.09


def measure(s,r):
    delta = np.linalg.norm(np.diff(s,axis=0),axis=-1).max()
    rough = 255*abs(np.diff(r,axis=0)).max()
    normal = 127.5*delta
    angle = np.degrees(2*np.arcsin(delta/2))
    peaks = np.zeros(2,int)
    u = np.clip((np.arange(256)/255-.04)/.9,0,1)
    for g in np.unique(u*u*(3-2*u)):
        v = np.concatenate((s*g,np.ones((N,P,1))),axis=-1)
        v /= np.linalg.norm(v,axis=-1,keepdims=True)
        a = np.floor(.5+255*(.09+g*r))
        b = np.floor(.5+127.5*(1+v))
        peaks = np.maximum(peaks,[int(abs(np.diff(x,axis=0)).max()) for x in (a,b)])
    return rough,normal,angle,int(max(rough,normal)<1-1e-9),*peaks


if __name__=='__main__':
    model = load_model()
    for mode in MODES:
        for phase in PHASES:
            x = measure(*coefficients(model,mode,phase))
            print(mode,phase,*(f'{v:.10f}' for v in x[:3]),*x[3:])
