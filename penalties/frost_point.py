"""One continuous tangent per field, reused at both frost precisions."""
import numpy as np
import frost_signed as s


def normalize(v,dv):
    length = np.linalg.norm(v,axis=1,keepdims=True)
    n = v/length
    return (dv-n*np.sum(n*dv,axis=1,keepdims=True))/length


def tangent(raw,gates,net):
    f = np.repeat(raw.ravel(),16)[:,None]
    g = np.repeat(gates.ravel(),16)[:,None]
    x = s.loc._features(np.tile(s.loc.M.S.UV,(raw.size,1)),f.ravel(),100)
    t = np.zeros_like(x)
    t[:,-1] = 2
    for j in (1,2,3):
        w = net[f'w{j}']
        x = x@w+net[f'b{j}']
        t = t@w
        if j<3:
            x = np.tanh(x)
            t *= 1-x*x
    boundary = (abs(x)==1.5).any(axis=1)
    t *= abs(x)<1.5
    x = np.clip(x,-1.5,1.5)
    derivative = g*(x+f*t)
    v = np.column_stack((.14*g*f*x[:,:2],np.ones(len(f))))
    dv = np.column_stack((.14*derivative[:,:2],np.zeros(len(f))))
    out = np.column_stack((normalize(v,dv),.42*g+.16*derivative[:,2:]))
    for row in s.derivatives(raw,raw,gates,net):
        np.testing.assert_allclose(row.reshape(-1,4)[~boundary],out[~boundary],atol=1e-13,rtol=1e-12)
    return out.reshape(*raw.shape,16,4),int(boundary.sum())


def compare(original,point,actual):
    predicted = np.any(point!=original,axis=1)
    observed = np.any(actual!=original,axis=1)
    different = point!=actual
    return np.column_stack((~predicted&observed,predicted&~observed,
                            different,different.any(axis=1)))


def gaps(fields):
    return np.column_stack([s.base.m.size(s.base.m.vector(fields[1][...,col]))-
                            s.base.m.size(s.base.m.vector(fields[0][...,col])) for col in s.COLS])


def report():
    raw,gates,render = s.base.inputs()
    fields = render(raw)
    labels = s.base.d.labels
    original = labels(fields)
    slopes,hits = zip(*(tangent(x,gates,s.loc.M.S.MODEL) for x in raw),strict=True)
    print('boundary',*hits)
    frozen = {}
    for bits in (8,16):
        grid,(lo,hi,options,agree,fail,control) = s.freeze(raw,gates,fields,bits)
        point = [a+t*(y-x)[:,:,None,None] for a,t,x,y in zip(fields,slopes,raw,grid,strict=True)]
        val = gaps(point)
        outside = np.maximum(0,np.maximum(lo-val,val-hi))
        frozen[bits] = (grid,agree|fail,labels(point),val,outside)
    for bits,(grid,resolved,predicted,val,outside) in frozen.items():
        measured = render(grid)
        actual = labels(measured)
        diff = compare(original,predicted,actual)
        assert (~resolved).sum()=={8:71,16:0}[bits]
        print('outside',bits,np.count_nonzero(outside),float(outside.max()))
        print('maximum',bits,*(f'{v*1e6:.9f}' for v in abs(gaps(measured)-val).max(axis=0)))
        for name,mask in [('all',np.ones(len(actual),dtype=bool)),
                          ('resolved',resolved),('unknown',~resolved)]:
            print(bits,name,mask.sum(),*diff[mask].sum(axis=0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
