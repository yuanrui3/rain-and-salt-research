"""Fixed-format CPU payloads for the five frozen material representations."""
import numpy as np
from blocks import encode, decode

DIRECT = {'full': tuple(range(16)), 'direct': (0,7,15), 'anchored': (5,10,15)}
RANK = {'centred': 2, 'offset': 3}
METHODS = (*DIRECT, *RANK)
CLEAR = np.array([0.,0.,.09])


def layout(name,h,w):
    if name not in METHODS or min(h,w)<4 or h%4 or w%4:
        raise ValueError('invalid layout')
    count = 16 if name=='full' else 3
    stride = 24+3*h*w//2
    used = count*stride+32*RANK.get(name,0)
    padded = used if name=='full' else 3*stride+96
    return count, stride, used, padded


def pack_map(a):
    limits = np.stack((a.min((0,1)),a.max((0,1)))).astype('<f4')
    lo,hi = limits.astype(float)
    x = np.divide(a-lo,hi-lo,out=np.zeros_like(a),where=hi!=lo)
    return limits.tobytes()+encode(x.clip(0.,1.))


def factor(a,name):
    n,h,w,d = a.shape
    rows = a.reshape(n,-1)
    center = rows.mean(0) if name=='centred' else np.tile(CLEAR,h*w)
    residual = rows-center
    _,_,vt = np.linalg.svd(residual,full_matrices=False)
    basis = vt[:RANK[name]].copy()
    for row in basis:
        if row[np.argmax(np.abs(row))]<0:
            row *= -1
    weights = (residual@basis.T).astype('<f2')
    if not np.isfinite(weights).all():
        raise ValueError('coefficient overflow')
    if name=='centred':
        basis = np.vstack((center,basis))
    return basis.reshape(3,h,w,d), weights


def pack(a,name):
    a = np.asarray(a,dtype=float)
    n,h,w,d = a.shape
    if n!=16 or d!=3 or not np.isfinite(a).all():
        raise ValueError('invalid material samples')
    count,stride,used,padded = layout(name,h,w)
    if name in DIRECT:
        maps,tail = a[list(DIRECT[name])], b''
    else:
        maps,weights = factor(a,name)
        tail = weights.tobytes()
    data = b''.join(map(pack_map,maps))+tail
    assert len(maps)==count and len(data)==used
    return data+bytes(padded-used)


def unpack(data,name,h,w):
    count,stride,used,padded = layout(name,h,w)
    if len(data)!=padded or any(data[used:]):
        raise ValueError('invalid length or padding')
    images = []
    for start in range(0,count*stride,stride):
        lo,hi = np.frombuffer(data,'<f4',6,start).astype(float).reshape(2,3)
        if not np.isfinite([lo,hi]).all() or np.any(hi<lo):
            raise ValueError('invalid range')
        unit = decode(data[start+24:start+stride],h,w)
        images.append(lo+unit*(hi-lo))
    if name in DIRECT:
        keys = DIRECT[name]
        if name=='anchored':
            keys = (0,*keys)
            images.insert(0,np.broadcast_to(CLEAR,(h,w,3)))
        return np.array(keys), np.stack(images), None
    coef = np.frombuffer(data[count*stride:used],'<f2').astype(float).reshape(16,RANK[name])
    if not np.isfinite(coef).all():
        raise ValueError('invalid weights')
    return np.arange(16), np.stack(images), coef


def reconstruct(data,name,h,w):
    """Return unprojected XY and roughness at key and half-key positions."""
    keys,maps,coef = unpack(data,name,h,w)
    p = np.interp(np.arange(31)/2,keys,np.arange(len(keys)))
    j = np.minimum(np.floor(p).astype(int),len(keys)-2)
    t = (p-j)[:,None]
    if coef is None:
        a = maps.reshape(len(keys),-1)
        out = (1-t)*a[j]+t*a[j+1]
    else:
        k = coef.shape[1]
        center = maps[0].ravel() if name=='centred' else np.tile(CLEAR,h*w)
        out = center+((1-t)*coef[j]+t*coef[j+1])@maps[-k:].reshape(k,-1)
    out = out.reshape(31,h,w,3)
    if not np.isfinite(out).all():
        raise ValueError('nonfinite reconstruction')
    return out
