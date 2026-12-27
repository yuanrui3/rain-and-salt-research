"""Local derivative intervals on the original four-cell material inputs."""
import numpy as np
import frost_input_bound as base
from ice import _features

M = base.M


def product(x,y):
    values = [a*b for a in x for b in y]
    return np.minimum.reduce(values),np.maximum.reduce(values)


def linear(x,w,b=0):
    p,n = np.maximum(w,0),np.minimum(w,0)
    return x[0]@p+x[1]@n+b,x[1]@p+x[0]@n+b


def activate(x,dx):
    a,b = map(np.tanh,x)
    lo = 1-np.maximum(a*a,b*b)
    hi = np.where((a<=0)&(b>=0),1.,1-np.minimum(a*a,b*b))
    return (a,b),product(dx,(lo,hi))


def clip(x,dx):
    a,b = x
    value = tuple(np.clip(v,-1.5,1.5) for v in x)
    return value,product(dx,(((a> -1.5)&(b<1.5)).astype(float),
                             ((a<=1.5)&(b>= -1.5)).astype(float)))


def intervals(raw,step,net):
    f = np.repeat(raw.ravel(),16)[:,None]
    u = np.tile(M.S.UV,(raw.size,1))
    inputs = (np.maximum(0,f-step),np.minimum(1,f+step))
    x = tuple(_features(u,t.ravel(),100) for t in inputs)
    direction = np.zeros_like(x[0])
    direction[:,-1] = 2
    dx = direction,direction
    for i in (1,2,3):
        w = net[f'w{i}']
        x = linear(x,w,net[f'b{i}'])
        dx = linear(dx,w)
        x,dx = activate(x,dx) if i<3 else clip(x,dx)
    change = product(inputs,dx)
    a,b = [r+t for r,t in zip(x,change,strict=True)]
    assert np.all(a<=b)
    norm = .14*np.linalg.norm(np.maximum(abs(a[:,:2]),abs(b[:,:2])),axis=1)
    rough = np.maximum(abs(.42+.16*a[:,2]),abs(.42+.16*b[:,2]))
    return np.column_stack((rough,norm)).reshape(*raw.shape,16,2)


def local_limits(raw,gates,bits,observer=None):
    step = .5/(2**bits-1)
    total = np.zeros((len(gates),16,2))
    for i,values in enumerate(raw):
        rates = intervals(values,step,M.S.MODEL)
        if observer is not None:
            observer(i,values,step,rates)
        total += (rates*gates[:,:,None,None]).sum(axis=1)
    return step*np.sqrt(np.mean(total**2,axis=1))


def report(observer=None):
    raw,gates,render = base.inputs()
    continuous = render(raw)
    _,labels,global_masks = base.freeze(continuous,gates,M.S.MODEL)
    gaps = np.column_stack([base.m.size(base.m.vector(continuous[1][...,col]))-
                            base.m.size(base.m.vector(continuous[0][...,col])) for col in base.COLS])
    active = np.any(gates>0,axis=1)
    strict = np.any(labels!=0,axis=1)
    frozen = {}
    for bits in base.BITS:
        bounds = local_limits(raw,gates,bits,observer)
        mask = base.m.certify(gaps,bounds)
        bounds.setflags(write=False)
        mask.setflags(write=False)
        frozen[bits] = bounds,mask
    for bits,(bounds,mask) in frozen.items():
        rounded = render([base.d.grid(x,bits)/(2**bits-1) for x in raw])
        field = base.audit(continuous,rounded,bounds,mask,labels)
        orig = global_masks[bits][1].all(axis=1)
        both = mask.all(axis=1)
        for j,col in enumerate(base.COLS):
            measured = sum(base.m.size(base.m.vector(a[...,col])-base.m.vector(b[...,col]))
                           for a,b in zip(continuous,rounded,strict=True))
            assert np.all(measured<=bounds[:,j])
        for name,keep in [('all',np.ones(len(labels),dtype=bool)),('strict',strict),('active',active)]:
            print(bits,name,keep.sum(),*mask[keep].sum(axis=0),both[keep].sum(),
                  (both&~orig&keep).sum(),(orig&~both&keep).sum(),(field&~both&keep).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
