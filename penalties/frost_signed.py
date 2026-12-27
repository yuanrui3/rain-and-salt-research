"""Interval prediction from the signed change of each input frost fraction."""
import numpy as np
import frost_local as loc

base = loc.base
mul = loc.product
COLS = base.COLS


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def sub(a,b):
    return a[0]-b[1],a[1]-b[0]


def square(box):
    a,b = box
    return np.where((a<=0)&(b>=0),0,np.minimum(a*a,b*b)),np.maximum(a*a,b*b)


def normal(v,dv):
    length = [np.sqrt(np.sum(x,axis=-1,keepdims=True)) for x in square(v)]
    inv = 1/length[1],1/length[0]
    dot = tuple(np.sum(x,axis=-1,keepdims=True) for x in mul(v,dv))
    return sub(mul(dv,inv),mul(v,mul(dot,(inv[0]**3,inv[1]**3))))


def derivatives(f,y,gates,net):
    # The third component of the unnormalized normal is always one.
    a,b = [np.repeat(x.ravel(),16)[:,None] for x in (f,y)]
    g = np.repeat(gates.ravel(),16)[:,None]
    uv = np.tile(loc.M.S.UV,(f.size,1))
    box = np.minimum(a,b),np.maximum(a,b)
    value = tuple(loc._features(uv,x.ravel(),100) for x in box)
    direction = np.zeros_like(value[0])
    direction[:,-1] = 2
    rate = direction,direction
    for j in (1,2,3):
        w = net[f'w{j}']
        value = loc.linear(value,w,net[f'b{j}'])
        rate = loc.linear(rate,w)
        value,rate = loc.activate(value,rate) if j<3 else loc.clip(value,rate)
    residual = mul(box,value)
    slope = add(value,mul(box,rate))
    v = tuple(np.column_stack((.14*g*x[:,:2],np.ones(len(g)))) for x in residual)
    dv = tuple(np.column_stack((.14*g*x[:,:2],np.zeros(len(g)))) for x in slope)
    rough = tuple(g*(.42+.16*x[:,2:]) for x in slope)
    # 0.09 + gate * (0.42 + 0.16*clipped) stays inside [0.04,1].
    out = tuple(np.column_stack((n,r)).reshape(*f.shape,16,4)
                for n,r in zip(normal(v,dv),rough,strict=True))
    assert np.all(out[0]<=out[1])
    return out


def predict_arm(f,y,gates,field):
    slope = derivatives(f,y,gates,loc.M.S.MODEL)
    delta = (y-f)[:,:,None,None]*np.array([-1,1,1,-1])[None,:,None,None]
    changes = mul(slope,(delta,delta))
    v = base.m.vector(field)
    interval = tuple(v+x.sum(axis=1) for x in changes)
    return tuple(np.column_stack([np.sqrt(np.sum(x[...,col],axis=2).mean(axis=1))
                                  for col in COLS]) for x in square(interval))


def possible(lo,hi):
    assert np.all(lo<=hi)
    eps = base.m.EPS
    return np.stack((lo< -eps,(lo<=eps)&(hi>= -eps),hi>eps),axis=-1)


def freeze(raw,gates,continuous,bits):
    rounded = [base.d.grid(x,bits)/(2**bits-1) for x in raw]
    arms = [predict_arm(x,y,gates,z) for x,y,z in zip(raw,rounded,continuous,strict=True)]
    lo,hi = sub(arms[1],arms[0])
    options = possible(lo,hi)
    labels = base.d.labels(continuous)
    contains = np.take_along_axis(options,(labels+1)[...,None],axis=2)[...,0]
    agree = (contains&(options.sum(axis=2)==1)).all(axis=1)
    fail = (~contains).any(axis=1)
    step = .5/(2**bits-1)
    total = sum((loc.intervals(x,step,loc.M.S.MODEL)*(gates*abs(y-x))[:,:,None,None]).sum(axis=1)
                for x,y in zip(raw,rounded,strict=True))
    limit = np.sqrt(np.mean(total**2,axis=1))
    gaps = np.column_stack([base.m.size(base.m.vector(continuous[1][...,col]))-
                            base.m.size(base.m.vector(continuous[0][...,col])) for col in COLS])
    control = base.m.certify(gaps,limit).all(axis=1)
    out = (lo,hi,options,agree,fail,control)
    for item in out:
        item.setflags(write=False)
    return rounded,out


def report():
    raw,gates,render = base.inputs()
    continuous = render(raw)
    original = base.d.labels(continuous)
    active = gates.any(axis=1)
    assert active.sum()==101
    frozen = {b:freeze(raw,gates,continuous,b) for b in (8,16)}
    for b,(grid,(lo,hi,options,agree,fail,control)) in frozen.items():
        fields = render(grid)
        labels = base.d.labels(fields)
        gap = np.column_stack([base.m.size(base.m.vector(fields[1][...,col]))-
                               base.m.size(base.m.vector(fields[0][...,col])) for col in COLS])
        outside = np.maximum(0,np.maximum(lo-gap,gap-hi))
        excluded = ~np.take_along_axis(options,(labels+1)[...,None],axis=2)[...,0]
        bad = (labels!=original).any(axis=1)
        assert bad.sum()=={8:84,16:9}[b]
        print('audit',b,np.count_nonzero(outside),float(outside.max()),excluded.sum(),
              (agree&bad).sum(),(fail&~bad).sum(),(control&bad).sum())
        for name,k in [('all',np.ones(164,dtype=bool)),('active',active)]:
            print(b,name,k.sum(),(bad&k).sum(),(fail&k).sum(),(agree&k).sum(),
                  (k&~agree&~fail).sum(),(k&control).sum(),(k&control&~agree).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
