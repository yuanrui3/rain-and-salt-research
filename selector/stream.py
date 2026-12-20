"""One code per 4x4 block across all sixteen material keys."""
from pathlib import Path
import sys
import numpy as np

TEXTURE = Path(__file__).resolve().parents[1] / 'texture'
sys.path.insert(0, str(TEXTURE))
from blocks import decode_scalar
from measure import project
from storage import reconstruct

N = 1024
STRIDE = 24600
CAPACITY = 74096
THRESHOLD = 1e-12
PURE = ('anchored', 'offset')
MIXED = ('level', 'change')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def parameters(header):
    ranges = np.frombuffer(header, '<f4', 36).astype(float).reshape(2,3,2,3)
    weights = np.frombuffer(header, '<f2', 48, 144).astype(float).reshape(16,3)
    require(np.isfinite(ranges).all() and np.all(ranges[:,:,0] <= ranges[:,:,1]),
            'invalid map range')
    require(np.isfinite(weights).all(), 'invalid coefficient')
    return ranges, weights


def fields(payload):
    require(type(payload) is bytes and len(payload)==73896, 'pure payload length')
    a = np.frombuffer(payload, 'u1', 3*STRIDE).reshape(3,STRIDE)
    xy = a[:,24:24+16*N].reshape(3,N,16)
    r = a[:,24+16*N:].reshape(3,N,8)
    return a[:,:24].tobytes(), np.concatenate((xy,r),axis=2).transpose(1,0,2)


def pack_selected(direct, basis, mask):
    """Gather split BC5 and BC4 planes into block-major records."""
    mask = np.asarray(mask)
    require(mask.shape==(32,32) and mask.dtype==np.bool_, 'selector shape or type')
    h0, a = fields(direct)
    h1, b = fields(basis)
    require(not any(direct[73800:]), 'direct padding')
    header = h0+h1+basis[73800:]
    parameters(header)
    bits = np.packbits(mask.ravel(), bitorder='little').tobytes()
    data = header+bits+np.where(mask.reshape(N,1,1), b, a).tobytes()
    require(len(data)==CAPACITY, 'mixed payload length')
    return data


def read(data):
    """Decode all unprojected keys and midpoints with only the mixed bytes."""
    require(type(data) is bytes and len(data)==CAPACITY, 'mixed payload length')
    ranges, weights = parameters(data)
    codes = np.unpackbits(np.frombuffer(data,'u1',128,240),bitorder='little')
    raw = np.frombuffer(data,'u1',offset=368).reshape(-1,8)
    unit = decode_scalar(raw).reshape(N,3,3,16).transpose(0,1,3,2)
    low, high = ranges[codes,:,0,None,:], ranges[codes,:,1,None,:]
    maps = low + unit*(high-low)
    values = np.empty((31,N,16,3))
    clear = np.array([0.,0.,.09])
    fixed, adaptive = (codes==0), (codes==1)
    # One coefficient row per half-key. Keep the three unprojected channels.
    a = np.arange(31)
    left = np.minimum(14, a//2)
    t = (a/2-left)[:,None]
    coeff = (1-t)*weights[left]+t*weights[left+1]
    if adaptive.any():
        bases = maps[adaptive].transpose(1,0,2,3).reshape(3,-1)
        values[:,adaptive] = clear + (coeff@bases).reshape(31,-1,16,3)
    if fixed.any():
        selected = maps[fixed].transpose(1,0,2,3)
        for j in range(31):
            k = min(2,j//10)
            f = (j-10*k)/10
            start = clear if k==0 else selected[k-1]
            values[j,fixed] = (1-f)*start+f*selected[k]
    require(np.isfinite(values).all(), 'reconstruction')
    return values.reshape(31,32,32,4,4,3).transpose(0,1,3,2,4,5).reshape(31,128,128,3)


def costs(blob, method, truth):
    """Training keys only. No action, weather or midpoint targets."""
    require(method in PURE, 'method')
    require(truth.shape==(16,128,128,3) and np.isfinite(truth).all(), 'normal reference')
    normal = project(reconstruct(blob,method,128,128)[::2])[0]
    e = normal - truth
    def reduce_blocks(x):
        loss = np.sum(x*x,axis=-1)
        return loss.reshape(len(x),32,4,32,4).mean(axis=(0,2,4))
    return np.stack((reduce_blocks(e),reduce_blocks(np.diff(e,axis=0))))


def choose(direct, basis, truth):
    gain = costs(direct,'anchored',truth)-costs(basis,'offset',truth)
    return gain>THRESHOLD
