"""Local slope and roughness sensitivity under four specular light rings."""
import numpy as np
from patch_light import directions,outputs,MODES,load_model,PHASES

RINGS = (5,15,30,60)
EPS = 1e-9


def response(x):
    # Bilinear dot products preserve the derivative of the real formula.
    v = np.array([0.,0.,1.])
    l = directions()
    h = (l+v)/np.sqrt(2+2*l[:,2:3])
    raw = np.column_stack([x[:,:2],np.ones(len(x))])
    n = raw/np.sqrt((raw*raw).sum(axis=1,keepdims=True))
    b = x[:,2:3]**4
    def denom(t):
        return t+np.sqrt(t*t+b*(1-t*t))
    c = n @ l.T
    d = n[:,2:3]
    f = .04+.96*(1-h[:,2])**5
    return (f*b*c)/(np.pi*(1+(b-1)*(n @ h.T)**2)**2*denom(c)*denom(d))


def derivative(x):
    h = 1e-20
    return np.stack([response(x+1j*h*e).imag/h for e in np.eye(3)],axis=-1)


def score(a):
    assert a.shape[-2:]==(8,3)
    return np.linalg.svd(a,compute_uv=False)[...,-1]/np.sqrt(8)


def points(model,mode):
    key,n,r = next(outputs(model,mode))
    assert key=='float' and n.shape==(3,4,16,3) and np.min(n[...,2])>0
    return np.concatenate([n[...,:2]/n[...,2:],r[...,None]],axis=-1).reshape(-1,3)


def summarize(a,geo):
    best = a.max(axis=1)
    win = a>=best[:,None]-EPS
    ties = win.sum(axis=1)>1
    for ring,z,flag in zip(RINGS,a.T,win.T):
        print('ring',ring,*('%.10e'%v for v in (z.min(),np.median(z),z.max())),
              int(sum(z<=EPS)),int(sum(flag & ~ties)))
    g = np.argmax(geo)
    assert sum(geo>=geo[g]-EPS)==1
    positive = np.flatnonzero(best>0)
    ratios = a[positive,g]/best[positive]
    k = ratios.argmin()
    b,p,i = np.unravel_index(positive[k],(3,4,16))
    print('ties',int(sum(ties)),'misses',int(sum(best-a[:,g]>EPS)),
          'worst','%.10e'%ratios[k],33+b,PHASES[p],i)


def study(check):
    lights = directions()[1:].reshape(4,8,3)
    geo = score(lights)
    theta = np.deg2rad(RINGS)
    np.testing.assert_allclose(geo,np.minimum(np.sin(theta)/np.sqrt(2),np.cos(theta)),atol=1e-14,rtol=0)
    print('geometry',*('%.10e'%z for z in geo))
    model = load_model()
    for mode in MODES:
        x = points(model,mode)
        jac = derivative(x)
        assert np.isfinite(jac).all()
        check(x,jac)
        for scale in (1.,.25):
            print(mode,scale)
            blocks = jac[:,1:].reshape(len(x),4,8,3)*[1.,1.,scale]
            summarize(score(blocks),geo)
