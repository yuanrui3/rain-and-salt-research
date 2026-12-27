"""Four coordinates for two unit normals, PairStoragePlan.md."""
from itertools import product
import numpy as np
from score import observations
from native_depth import drift, rms
from contrast_storage import quant

WIDTHS = range(8,19)
PAIRED = ('slope_delta','xy_delta')


def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)


def slope(n):
    return n[...,:2]/n[...,2:]


def lift(x):
    z = 1-(x*x).sum(axis=-1,keepdims=True)
    assert z.min()>0
    return np.concatenate((x,np.sqrt(z)),axis=-1)


def direction(x):
    return unit(np.concatenate((x,np.ones_like(x[...,:1])),axis=-1))


def restore(field,method,b=None,c=None,scale=1):
    def code(y,width,limit=scale):
        if np.max(abs(y))>limit:
            raise ValueError('out of range')
        return y if width is None else quant(y,width,limit)
    if method=='xy':
        return lift(code(field[...,:2],b))
    if method=='slope':
        return direction(code(slope(field),b))
    u,v = field[:,::2],field[:,1::2]
    h = code((u-v)[...,:2],c,1/32)
    if method=='xy_delta':
        p = code(((u+v)/2)[...,:2],b)
        left,right = lift(p+h/2),lift(p-h/2)
    else:
        assert method=='slope_delta'
        p = code(slope(u+v),b)
        delta = np.concatenate((h,-(p*h).sum(axis=-1,keepdims=True)),axis=-1)
        scale = 1-(delta*delta).sum(axis=-1,keepdims=True)/4
        assert scale.min()>0
        center = direction(p)*np.sqrt(scale)
        left,right = center+delta/2,center-delta/2
    return np.stack((left,right),axis=2).reshape(field.shape)


def metrics(x,y):
    assert y[...,2].min()>0 and np.max(abs(np.linalg.norm(y,axis=-1)-1))<=1e-12
    err = np.linalg.norm(y-x,axis=-1)
    return 2*np.degrees(np.arcsin(err.max()/2)),np.sqrt(np.mean(err**2)),rms(drift(y)-drift(x))/rms(drift(x))


def main():
    data = [a for _,_,a,_ in observations()]
    print('method b c bits angle endpoint_rms relative_drift pass')
    for name in (*PAIRED,'xy','slope'):
        for x in data:
            assert np.max(abs(x-restore(x,name)))<=1e-12
        valid = []
        for b,c in (product(WIDTHS,repeat=2) if name in PAIRED else zip(WIDTHS,WIDTHS)):
            size = 2*(b+c)
            angle,error,relative = np.max([metrics(x,restore(x,name,b,c)) for x in data],axis=0)
            ok = angle<=.01 and relative<=.1
            print(name,b,c,size,f'{angle:.10f}',f'{error:.12f}',f'{relative:.10f}',int(ok))
            if ok:
                valid.append((size,b,c))
        least = min(valid)[0] if valid else None
        print('summary',name,len(valid),least,*(f'{b}/{c}' for size,b,c in valid if size==least))


if __name__=='__main__':
    main()
