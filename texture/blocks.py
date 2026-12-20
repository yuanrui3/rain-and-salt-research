"""Small CPU encoder for unsigned BC5 (XY) plus BC4 (roughness).

Selectors minimize scalar squared error among a fixed set of endpoint pairs.
The decoder uses the ideal rational palette in floating point.
"""
import numpy as np

SHIFTS = np.arange(16,dtype=np.uint64)*3


def palette(a,b):
    x,y = a.astype(float),b.astype(float)
    cols = [x,y]
    for j in range(2,8):
        p = ((8-j)*x+(j-1)*y)/7
        q = ((6-j)*x+(j-1)*y)/5 if j<6 else (j-6)*255
        cols.append(np.where(a>b,p,q))
    return np.stack(cols,axis=-1)/255


def encode_scalar(samples):
    x = np.asarray(samples,dtype=float)
    if (x.ndim!=2 or x.shape[1]!=16 or not np.isfinite(x).all()
            or np.any(x<0) or np.any(x>1)):
        raise ValueError('expected rows of 16 finite unit samples')
    lo = x.min(axis=1)*255
    hi = x.max(axis=1)*255
    best = np.full(len(x),np.inf)
    payload = np.zeros((len(x),8),dtype=np.uint8)
    for high,low in ((np.rint(hi),np.rint(lo)),(np.ceil(hi),np.floor(lo))):
        for a,b in ((high,low),(low,high)):
            dist = (x[:,:,None]-palette(a,b)[:,None,:])**2
            idx = dist.argmin(axis=-1)
            error = dist.min(axis=-1).sum(axis=1)
            selected = error<best
            if not selected.any():
                continue
            best[selected] = error[selected]
            bits = np.bitwise_or.reduce(idx[selected].astype(np.uint64)<<SHIFTS,axis=1)
            payload[selected,0] = a[selected]
            payload[selected,1] = b[selected]
            payload[selected,2:] = (bits[:,None]>>(8*np.arange(6,dtype=np.uint64)))&255
    return payload


def decode_scalar(data):
    assert data.ndim==2 and data.shape[1]==8 and data.dtype==np.uint8
    bits = data[:,2:].astype(np.uint64) @ (1 << (8*np.arange(6,dtype=np.uint64)))
    idx = (bits[:,None]>>SHIFTS)&7
    return np.take_along_axis(palette(data[:,0],data[:,1]),idx.astype(int),axis=1)


def encode(image):
    h,w,d = image.shape
    if d!=3 or h%4 or w%4:
        raise ValueError('expected three channels and dimensions divisible by four')
    groups = image.reshape(h//4,4,w//4,4,3).transpose(0,2,1,3,4).reshape(-1,16,3)
    x,y,r = (encode_scalar(groups[:,:,k]) for k in range(3))
    return np.hstack([x,y]).tobytes()+r.tobytes()


def decode(data,h,w):
    if h%4 or w%4 or len(data)!=h*w*3//2:
        raise ValueError('invalid payload dimensions')
    raw = np.frombuffer(data,dtype=np.uint8).reshape(-1,8)
    n = h*w//16
    parts = [raw[:2*n:2], raw[1:2*n:2], raw[2*n:]]
    decoded = np.stack([decode_scalar(v) for v in parts],axis=-1)
    return decoded.reshape(h//4,w//4,4,4,3).transpose(0,2,1,3,4).reshape(h,w,3)
