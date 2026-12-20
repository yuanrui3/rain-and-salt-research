"""Byte-level audit and reference choices independent of mixed reconstruction."""
import numpy as np
from stream import TEXTURE
import audit


def check_records(data, direct, basis, selected):
    """Reassemble the entire stream from offsets, including bit ordering."""
    assert len(direct)==len(basis)==73896
    assert len(data)==74096
    assert selected.shape==(32,32) and selected.dtype==np.bool_
    i = 0
    for src in (direct,basis):
        for pos in (0,24600,49200):
            assert data[i:i+24]==src[pos:pos+24]
            i += 24
    assert data[144:240]==basis[-96:]
    for row in range(32):
        for col in range(32):
            idx = row*32+col
            mode = (data[240+idx//8]>>(col%8)) & 1
            assert mode==int(selected[row,col])
            source = (direct,basis)[mode]
            for layer in range(3):
                pos = 368+72*idx+24*layer
                start = layer*24600+24
                xy = start+16*idx
                r = start+16384+8*idx
                assert data[pos:pos+24]==source[xy:xy+16]+source[r:r+8]


def gather(a,b,mask):
    tiles = mask.repeat(4,axis=0).repeat(4,axis=1)
    return np.where(tiles[None,:,:,None],b,a)


def readers(direct,basis):
    return audit.read(direct,'anchored'), audit.read(basis,'offset')


def normals(x):
    a,b = x[...,0],x[...,1]
    h = np.sqrt(np.maximum(0.,1-(a*a+b*b)))
    return np.stack((a,b,h),axis=-1)/np.sqrt(a*a+b*b+h*h)[...,None]


def choose_loop(a,b,target):
    errors = [normals(x[::2])-target for x in (a,b)]
    choices = np.zeros((2,32,32),dtype=bool)
    for row in range(32):
        for col in range(32):
            scores = []
            for error in errors:
                e = error[:,row*4:row*4+4,col*4:col*4+4]
                inc = e[1:]-e[:-1]
                scores.append(np.array([np.sum(e**2)/256, np.sum(inc**2)/240]))
            choices[:,row,col] = scores[0]-scores[1] > 1e-12
    return choices


def close(x,y):
    np.testing.assert_allclose(x,y,atol=1e-12,rtol=0.,equal_nan=False)


def site_terms(pred,truth):
    """One row per projected site. Evaluate each pure control before gathering."""
    p = (pred-truth).reshape(-1,4,64,4)
    signed = (p[:,1]-p[:,0])+(p[:,2]-p[:,3])
    e = (p*p).mean(axis=(0,1))
    i = (signed*signed).mean(axis=0)
    def channels(x):
        return np.stack([x[:,:3].sum(axis=1),x[:,3]],axis=1)
    return np.stack([channels(e),channels(i),channels(i-4*e)],axis=-1)


def gather_terms(parts,bits):
    assert parts.shape==(2,64,2,3) and bits.shape==(64,)
    # Keep the same site choice at all four endpoints.
    return np.stack([parts[int(flag),j] for j,flag in enumerate(bits)]).mean(axis=0)
