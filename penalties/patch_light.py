"""Directional response to the full-coverage frost witness."""
from patch_replay import np,render,load_model,MODES,UV,PHASES,evaluate


def directions():
    t = np.deg2rad(np.repeat([5,15,30,60],8))
    p = np.tile(np.arange(8)*np.pi/4,4)
    ring = np.column_stack((np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)))
    return np.vstack(([0.,0.,1.],ring))


def signal(n,r):
    light = directions()
    half = light+[0.,0.,1.]
    half /= np.linalg.norm(half,axis=1,keepdims=True)
    c = n@light.T
    d = n[...,2:3]
    assert c.min()>0 and d.min()>0 and r.min()>0
    a2 = r[...,None]**4
    D = a2/(np.pi*(1+(a2-1)*(n@half.T)**2)**2)
    def G(x):
        return 2*x/(x+np.sqrt(a2+(1-a2)*x*x))
    F = .04+.96*(1-half[:,2])**5
    return D*G(c)*G(d)*F/(4*d)


def outputs(model,mode):
    codes = np.array([[255,i] for i in (33,34,35)])
    values = np.stack([[evaluate(UV,np.full(len(UV),f/255),p,1,model,mode)
                        for p in PHASES] for _,f in codes])
    yield 'float',values[...,:3],values[...,3]
    # render flattens site first, phase second. Restore the float layout.
    b = render(codes,mode,model).reshape(len(codes),len(UV),len(PHASES),4).swapaxes(1,2)
    np.testing.assert_array_equal(b,np.floor(values*[127.5,127.5,127.5,255]+[128,128,128,.5]))
    n = b[...,:3]/127.5-1
    yield 'packed',n/np.linalg.norm(n,axis=-1,keepdims=True),b[...,3]/255


def describe(n,r):
    for name,y in [('both',signal(n,r)),('normal',signal(n,r[:1])),('rough',signal(n[:1],r))]:
        error = abs(y[1:]-y[0])
        diff = error[0]-error[1]
        numbers = [f'{v:.8f}' for x in error for v in (np.sqrt(np.mean(x*x)),x.max())]
        counts = [(diff>1e-10).sum(),(abs(diff)<=1e-10).sum(),(diff< -1e-10).sum()]
        peak = []
        if name=='both':
            p,i,j = np.unravel_index(diff.argmax(),diff.shape)
            peak = [PHASES[p],i,j,f'{diff.max():.8f}']
        yield name,*numbers,*counts,*peak


if __name__=='__main__':
    model = load_model()
    for mode in MODES:
        for fmt,n,r in outputs(model,mode):
            for row in describe(n,r):
                print(mode,fmt,*row)
