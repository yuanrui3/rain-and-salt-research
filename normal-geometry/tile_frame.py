"""Fit a frame per registered 16-site tile. See TileFramePlan.md."""
import numpy as np
from pair_rotation import rotation, settings
from pair_storage import PAIRED, slope, direction, quant, restore, metrics
from score import observations

ANGLES = (0,5,15,30,40)
WIDTHS = (6,8,10,12,16)


def tiles(x):
    return x.reshape(164,2,2,16,3).reshape(328,2,16,3)


def basis(x):
    v = direction(x)
    r = np.zeros((len(v),3,3))
    u = v[:,:2]
    r[:,:2,:2] = np.eye(2)-u[:,:,None]*u[:,None,:]/(1+v[:,2,None,None])
    r[:,:,2] = v
    r[:,2,:2] = -u
    assert np.max(abs(r.transpose(0,2,1) @ r-np.eye(3)))<1e-12
    return r


def local(field,f):
    t = tiles(field)
    center = t.sum(axis=(1,2))
    assert center[:,2].min()>0
    a = slope(center)
    bad = (abs(a)>1).any(axis=-1)
    r = basis(quant(a,f,1))
    x = t @ r[:,None]
    bad |= (x[...,2]<=0).any(axis=(1,2))
    return x,r,bad


def evaluate(field,frame,setting):
    name,b,c,scale = setting
    x,r,bad = frame
    invalid = bad.copy()
    if name in PAIRED:
        p = x.mean(axis=1,keepdims=True)
        invalid |= (abs(x[:,0,:,:2]-x[:,1,:,:2])>1/32).any(axis=(1,2))
    else:
        p = x
    y = slope(p) if name.startswith('slope') else p[...,:2]
    invalid |= (abs(y)>scale).any(axis=(1,2,3))
    if invalid.any():
        return invalid.sum(),None
    recovered = restore(x,name,b,c,scale) @ r.transpose(0,2,1)[:,None]
    a,_,d = metrics(field,recovered.reshape(field.shape))
    return 0,(a,d)


def main():
    fields = list(observations())
    good = {}
    print('method scale f angle arm frost failed_tiles peak relative pass')
    for f in WIDTHS:
        for angle in ANGLES:
            for arm,kind,a,_ in fields:
                field = a @ rotation(angle).T
                frame = local(field,f)
                for setting in settings():
                    name,b,c,scale = setting
                    n,v = evaluate(field,frame,setting)
                    ok = v is not None and v[0]<=.01 and v[1]<=.1
                    good[setting,f] = good.get((setting,f),0)+int(ok)
                    row = '- -' if v is None else f'{v[0]:.10f} {v[1]:.10f}'
                    print(name,scale,f,angle,arm,kind,n,row,int(ok))
    for setting in settings():
        name,b,c,scale = setting
        for f in WIDTHS:
            print('summary',name,scale,f,good[setting,f],328*(2*f+32*(b+c))//8)


if __name__=='__main__':
    main()
