"""Two independently addressable, range-scaled BC5 textures for the normal pair."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
import normal_pair

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'texture'))
from blocks import encode_scalar,decode_scalar

MODES = ('Chart','Linear','Arc')
ORIGINS = tuple(product(range(4),repeat=2))
BYTES = 336


def put(field,origin):
    v = np.asarray(field,dtype=float)
    if v.shape!=(221,2) or not np.isfinite(v).all() or origin not in ORIGINS:
        raise ValueError('finite 17 by 13 field and valid origin required')
    with np.errstate(over='ignore'):
        bounds = np.array([v.min(0),v.max(0)],dtype='<f4')
    if not np.isfinite(bounds).all():
        raise ValueError('range overflow')
    low,high = bounds.astype(float)
    samples = np.divide(v-low,high-low,out=np.zeros_like(v),where=high>low)
    image = samples.clip(0,1).reshape(17,13,2).transpose(1,0,2)
    x,y = origin
    padded = np.pad(image,((y,3-y),(x,3-x),(0,0)),mode='edge')
    tiles = padded.reshape(4,4,5,4,2).transpose(0,2,1,3,4).reshape(20,16,2)
    body = np.hstack([encode_scalar(tiles[:,:,i]) for i in (0,1)])
    return bounds.tobytes()+body.tobytes()


def get(blob,origin):
    if len(blob)!=BYTES or origin not in ORIGINS:
        raise ValueError('texture size or origin')
    low,high = np.frombuffer(blob,'<f4',count=4).reshape(2,2).astype(float)
    if not np.isfinite([low,high]).all() or np.any(low>high):
        raise ValueError('range')
    data = np.frombuffer(blob,'u1',offset=16).reshape(40,8)
    blocks = np.stack([decode_scalar(data[i::2]) for i in (0,1)],axis=-1)
    image = blocks.reshape(4,5,4,4,2).transpose(0,2,1,3,4).reshape(16,20,2)
    x,y = origin
    selected = image[y:y+13,x:x+17].transpose(1,0,2).reshape(221,2)
    return selected*(high-low)+low


def encode(normals,mode,origin):
    if mode not in MODES:
        raise ValueError('representation')
    return b''.join(put(v,origin) for v in normal_pair.fields(normals,mode))


def decode(blob,mode,origin):
    if mode not in MODES or len(blob)!=2*BYTES:
        raise ValueError('representation or byte count')
    uv = np.stack([get(b,origin) for b in (blob[:BYTES],blob[BYTES:])])
    result = normal_pair.restore(uv,mode)
    normal_pair.check(result,(2,221,3))
    if np.max(abs(normal_pair.length(result)-1))>1e-12 or np.min(result[...,2])<=0:
        raise ValueError('invalid reconstructed normal')
    return uv,result
