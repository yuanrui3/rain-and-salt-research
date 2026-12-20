"""Two layouts for the same 64 sites. Axes in the API are column then row."""
import numpy as np
from blocks import encode,decode
from storage import pack_map,factor
from registered import PIXELS

OFFSETS = tuple((u,v) for v in range(4) for u in range(4))
X,Y = np.array(PIXELS).T
U,V = np.array(OFFSETS).T


def at_sites(image):
    return image[Y,X]


def moving(image):
    return image[Y[None,:]+V[:,None],X[None,:]+U[:,None]]


def gathered(a):
    # Keep the scaling of the entire source map even when encoding only 64 blocks.
    lo,hi = np.array([a.min((0,1)),a.max((0,1))],dtype='<f4').astype(float)
    unit = np.divide(a-lo,hi-lo,out=np.zeros_like(a,dtype=float),where=hi!=lo).clip(0.,1.)
    rows = Y[None,:,None,None]-V[:,None,None,None]+np.arange(4)[None,None,:,None]
    cols = X[None,:,None,None]-U[:,None,None,None]+np.arange(4)[None,None,None,:]
    strip = unit[rows,cols].reshape(-1,4,3)
    blob = encode(strip)
    assert len(blob)==16*64*24
    blocks = decode(blob,len(strip),4).reshape(16,64,4,4,3)
    restored = lo+blocks*(hi-lo)
    fixed_sites = restored[np.arange(16),:,V,U]
    fixed_blocks = restored[0].reshape(64,16,3).transpose(1,0,2)
    return np.stack([fixed_sites,fixed_blocks])


def rolled(a):
    """Validate by translating the full image before coding and undoing it after."""
    sites = []
    for u,v in OFFSETS:
        blob = pack_map(np.roll(a,(v,u),axis=(0,1)))
        assert len(blob)==24600
        lo,hi = np.frombuffer(blob,dtype='<f4',count=6).astype(float).reshape(2,3)
        decoded = decode(blob[24:],128,128)
        restored = np.roll(lo+decoded*(hi-lo),(-v,-u),axis=(0,1))
        sites.append(restored[8::16,8::16].reshape(64,3))
        if (u,v)==(0,0):
            moved = np.stack([restored[8+j::16,8+i::16].reshape(64,3)
                              for i,j in OFFSETS])
    return np.stack([sites,moved])


def grid(a):
    assert a.shape==(128,128,3) and np.isfinite(a).all()
    out = gathered(a)
    np.testing.assert_allclose(out,rolled(a),atol=1e-12,rtol=0)
    np.testing.assert_array_equal(out[0,0],out[1,0])
    return out


def methods(keys):
    """Shape of each output is (layout, offset, state, site, channel)."""
    raw = np.stack([np.broadcast_to(at_sites(a),(16,64,3)) for a in keys])
    free = np.stack([raw,np.stack([moving(a) for a in keys])]).transpose(0,2,1,3,4)
    full = np.stack([grid(a) for a in keys],axis=2)
    fields,weights = factor(keys,'offset')
    assert weights.dtype==np.dtype('<f2') and weights.nbytes==96
    b = np.stack([grid(a) for a in fields])
    anchored = np.einsum('ik,kabsc->abisc',weights.astype(float),b)+[0.,0.,.09]
    return {'full':full,'offset':anchored,'uncompressed':free}
