"""One pass on indices of the signed half-difference, using normals only."""
import numpy as np
from coherence import weights
import block_pair as codec
from blocks import palette

MODES = ('Original','Site','Area')


def addresses(origin,c):
    if origin not in codec.ORIGINS or c not in (0,1):
        raise ValueError('origin or channel')
    i = np.arange(221)
    x,y = i//13+origin[0],i%13+origin[1]
    start = 352+16*(5*(y//4)+x//4)+8*c
    shift = 3*(4*(y%4)+x%4)
    return start,shift


def replace(blob,pos,shift,index):
    if not 0<=index<8 or shift not in range(0,48,3):
        raise ValueError('selector')
    raw = int.from_bytes(blob[pos+2:pos+8],'little')
    raw = (raw & ~(7<<int(shift))) | (int(index)<<int(shift))
    blob[pos+2:pos+8] = raw.to_bytes(6,'little')


def residual(pair,ref):
    return (pair[1]-pair[0])-(ref[1]-ref[0])


def matrix(mode):
    w = weights(5)
    g = w.T@w/len(w)
    if mode=='Site':
        return np.diag(np.diag(g))
    if mode=='Area':
        return g
    raise ValueError('objective')


def objective(e,mode):
    w = weights(5)
    if mode=='Area':
        return np.square(w@e).sum()/len(w)
    if mode=='Site':
        return np.mean(np.square(w)@np.square(e).sum(1))
    raise ValueError('objective')


def select(old,proposals,good,g,i):
    delta = proposals-old[i]
    change = 2*(delta@(g[i]@old))+g[i,i]*np.square(delta).sum(1)
    change[~good] = np.inf
    k = int(change.argmin())
    return (k,change[k]) if change[k]<-1e-18 else (None,0.)


def refine(ref,origin,mode):
    raw = codec.encode(ref,'Linear',origin)
    if mode=='Original':
        return raw,0
    uv,pair = codec.decode(raw,'Linear',origin)
    e = residual(pair,ref)
    g = matrix(mode)
    initial = objective(e,mode)
    total = 0.
    payload = bytearray(raw)
    data = np.frombuffer(raw,'u1')
    low,high = np.frombuffer(raw,'<f4',count=4,offset=336).astype(float).reshape(2,2)
    changed = 0
    for c in (0,1):
        start,shift = addresses(origin,c)
        choices = low[c]+(high[c]-low[c])*palette(data[start],data[start+1])
        # Per-site reconstruction has no spatial dependencies.
        candidates = []
        for k in range(8):
            test = uv.copy()
            test[1,:,c] = choices[:,k]
            candidates.append(codec.normal_pair.restore(test,'Linear'))
        trial = np.stack(candidates,axis=2)
        errors = residual(trial,ref[:,:,None,:])
        good = (trial[...,2]>0).all(axis=0)
        for i in range(221):
            k,step = select(e,errors[i],good[i],g,i)
            if k is None:
                continue
            replace(payload,start[i],shift[i],k)
            uv[1,i,c] = choices[i,k]
            e[i] = errors[i,k]
            total += step
            changed += 1
    coords,decoded = codec.decode(payload,'Linear',origin)
    np.testing.assert_allclose(coords,uv,rtol=0,atol=1e-14)
    np.testing.assert_allclose(residual(decoded,ref),e,rtol=0,atol=1e-14)
    final = objective(residual(decoded,ref),mode)
    assert final<=initial+1e-14 and abs(final-initial-total)<=1e-14
    return bytes(payload),changed
