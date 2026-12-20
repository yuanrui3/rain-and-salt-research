"""Sample fixed sites from the serialized material with two interpolation paths."""
from hashlib import sha256
from struct import unpack_from
import numpy as np
from audit import maps
from storage import METHODS, pack, reconstruct
from measure import project
from test_storage import IDS, SIZES

GRID = tuple(range(8,128,16))
PIXELS = tuple((x,y) for y in GRID for x in GRID)
UV = (np.asarray(PIXELS)+.5)/128
ORD = np.array([128*y+x for x,y in PIXELS])


def encode_set(phase,keys):
    """Record the expected layout at creation, before passing bytes to either reader."""
    records = tuple((name,pack(keys,name)) for name in METHODS)
    labels = tuple((name,sha256(blob).digest()) for name,blob in records)
    return (phase,PIXELS,labels),records


def validate(expected,phase,pixels,records):
    if tuple(name for name,_ in records)!=tuple(SIZES) or pixels!=PIXELS:
        raise ValueError('missing or reordered sites or methods')
    labels = []
    for name,blob in records:
        if len(blob)!=max(73896,SIZES[name]):
            raise ValueError('incorrect payload length')
        labels.append((name,sha256(blob).digest()))
    if expected!=(phase,pixels,tuple(labels)):
        raise ValueError('phase or payload mismatch')


def take(keys):
    return keys.reshape(16,128*128,3)[:,ORD]


def from_keys(keys,f):
    if not np.isfinite(f).all() or np.any((f<0)|(f>1)):
        raise ValueError('invalid frost')
    t = f.ravel()*15
    j = np.minimum(t.astype(int),14)
    alpha = (t-j)[:,None,None]
    return (1-alpha)*keys[j]+alpha*keys[j+1]


def from_maps(blob,name,f):
    """Second reader evaluates the original key schedule or the basis weights first."""
    m = maps(blob,16 if name=='full' else 3)[:,8::16,8::16].reshape(-1,64,3)
    levels = f.ravel()
    if name in IDS:
        positions = np.asarray(IDS[name])/15
        if name=='anchored':
            positions = np.r_[0.,positions]
            m = np.concatenate([np.broadcast_to([0.,0.,.09],(1,64,3)),m])
        raw = np.empty((len(levels),64,3))
        for i,k in np.ndindex(64,3):
            raw[:,i,k] = np.interp(levels,positions,m[:,i,k])
        return raw
    count = 2 if name=='centred' else 3
    w = np.array(unpack_from('<'+str(16*count)+'e',blob,73800)).reshape(16,count)
    coeff = [np.interp(levels,np.arange(16)/15,v) for v in w.T]
    base = m[0] if name=='centred' else np.array([0.,0.,.09])
    return base+sum(v[:,None,None]*b for v,b in zip(coeff,m[-count:]))


def checked(x,other):
    np.testing.assert_allclose(x,other,atol=1e-12,rtol=0.)
    n,r,disk,clamp = project(x)
    u,v,s = other.transpose(2,0,1)
    q = u*u+v*v
    z = np.sqrt(np.clip(1-q,0.,1.))
    norm = np.sqrt(q+z*z)
    audit = np.stack([u/norm,v/norm,z/norm,s.clip(0.,1.)],axis=-1)
    pred = np.concatenate([n,r[...,None]],axis=-1)
    np.testing.assert_allclose(pred,audit,atol=1e-12,rtol=0.)
    assert disk==np.count_nonzero(q>1) and clamp==np.count_nonzero(s!=audit[...,3])
    return pred,audit,(disk,clamp)


def predictions(phase,keys,manifest,records,f):
    validate(manifest,phase,PIXELS,records)
    for name,blob in records:
        raw = take(reconstruct(blob,name,128,128)[::2])
        yield name,checked(from_keys(raw,f),from_maps(blob,name,f))
    raw = take(keys)
    alt = keys[:,8::16,8::16].reshape(16,64,3)
    other = np.column_stack([np.interp(f.ravel(),np.arange(16)/15,x)
                             for x in alt.reshape(16,-1).T]).reshape(-1,64,3)
    yield 'uncompressed',checked(from_keys(raw,f),other)
