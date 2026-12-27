"""Adjacent two-channel perturbations on feasible and unrestricted code pairs."""
from patch_gate import coefficients,MODES,PHASES,N,P,np,load_model

STEPS = ((1,0),(1,1),(1,-1),(0,1))


def smooth(t):
    u = np.clip(t,0,1)
    return u*u*(3-2*u)


def ceilings():
    target = (np.arange(255)+.5)/255
    lo,hi = np.zeros(255),np.ones(255)
    for i in range(55):
        mid = (lo+hi)/2
        mask = smooth(mid)<target
        lo,hi = np.where(mask,mid,lo),np.where(mask,hi,mid)
    upper = np.r_[1.25*hi,1.6]
    f = 216.75*smooth(upper/1.6)+.5
    assert abs(f-np.rint(f)).min()>1e-9
    return np.floor(f).astype(int)


def table(s,r):
    g = smooth((np.arange(256)/255-.04)/.90)[:,None,None]
    z = np.ones((256,N,P,4))
    z[:,:,:,:2] = g[:,:,:,None]*s
    n = z[:,:,:,:3]
    n /= np.linalg.norm(n,axis=-1,keepdims=True)
    n += 1
    n *= 127.5
    z[:,:,:,3] = 255*(.09+g*r)
    return z


def edges(z,dc,df,limit):
    i,j = max(0,-df),N-max(0,df)
    a = z[:256-dc,i:j]
    b = z[dc:,i+df:j+df]
    raw = abs(a-b)
    diff = abs(np.floor(a+.5)-np.floor(b+.5))
    valid = (np.arange(i,j)<=limit[:256-dc,None]) & (np.arange(i,j)+df<=limit[dc:,None])
    def peaks(v):
        return np.stack((v[:,:,:,3].max(axis=2),v[:,:,:,:3].max(axis=(2,3))),axis=-1)
    x,y = peaks(diff),peaks(raw)
    rows = []
    for domain,m in [('all',np.ones_like(valid)),('admitted',valid)]:
        fail = (x>1).any(axis=2)&m
        rows.append((domain,int(m.sum()),int(fail.sum()),*x[m].max(axis=0).astype(int),*y[m].max(axis=0)))
    if fail.any():
        c,f = np.argwhere(fail)[0]
        k = np.flatnonzero((diff[c,f]>1).any(axis=1))[0]
        return rows,(c,f+i,k)
    return rows,None


def main():
    limit = ceilings()
    model = load_model()
    witness = None
    for mode in MODES:
        for phase in PHASES:
            z = table(*coefficients(model,mode,phase))
            for dc,df in STEPS:
                rows,first = edges(z,dc,df,limit)
                for domain,count,bad,a,b,x,y in rows:
                    print(mode,phase,dc,df,domain,count,bad,a,b,f'{x:.10f}',f'{y:.10f}')
                if witness is None and first is not None:
                    witness = (mode,phase,dc,df,*first)
    if witness:
        print('first',*witness)


if __name__=='__main__':
    main()
