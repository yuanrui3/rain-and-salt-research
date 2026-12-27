"""Fixed-layout paired synthetic material, no external metadata."""
from math import sqrt,hypot
import numpy as np
from tile_frame import tiles,basis
from pair_storage import slope,unit
from transport_hold import carry
from tile_pack import frame

SIZE = 45100
TILE = 1100


def signed(x,n,scale):
    if not abs(x)<=scale:
        raise ValueError('range')
    k = 2**(n-1)-1
    return format(k+round(float(x)/scale*k),f'0{n}b')


def write(normals,rough):
    t = tiles(normals)
    h = slope(t.sum(axis=(1,2)))
    if abs(h).max()>1:
        raise ValueError('header')
    q = basis(np.rint(h*31)/31)
    a,b = np.moveaxis(t @ q[:,None],1,0)
    m = unit(a+b)
    p,v = slope(m),carry(a-b,m,False)
    gloss = rough.reshape(328,2,16)
    bits = []
    for i,(x,y) in enumerate(h):
        bits.extend([signed(x,6,1),signed(y,6,1)])
        for j in range(16):
            bits.extend(signed(t,10,15/128) for t in p[i,j])
            bits.extend(signed(t,13,1/32) for t in v[i,j,:2])
            u,w = gloss[i,:,j]
            if not 0<=u<=1 or not 0<=w<=1:
                raise ValueError('roughness')
            bits.extend([format(round((u+w)*.5*1023),'010b'),signed(u-w,12,1/8)])
    raw = ''.join(bits)
    assert len(raw)==SIZE*8
    return int(raw,2).to_bytes(SIZE,'big')


def read(data):
    if len(data)!=SIZE:
        raise ValueError('length')
    it = iter(data)
    remaining = buffer = 0
    def get(n,scale=None):
        nonlocal remaining,buffer
        while remaining<n:
            buffer = 256*buffer+next(it)
            remaining += 8
        remaining -= n
        v = buffer>>remaining
        buffer %= 1<<remaining
        if scale is None:
            return v/(2**n-1)
        k = 2**(n-1)-1
        if v>2*k:
            raise ValueError('reserved')
        return (v-k)*scale/k
    records = []
    for _ in range(328):
        rotation = frame(get(6,1),get(6,1))
        cells = []
        for j in range(16):
            x,y = get(10,15/128),get(10,15/128)
            a,b = get(13,1/32),get(13,1/32)
            mean,diff = get(10),get(12,1/8)
            z = sqrt(1-(a*a+b*b)/4)
            rows = []
            for sign in (1,-1):
                normal = rotation @ (frame(x,y) @ [sign*a/2,sign*b/2,z])
                value = mean+sign*diff/2
                if normal[2]<=0 or not 0<=value<=1:
                    raise ValueError('endpoint')
                rows.append([*normal,value])
            cells.append(rows)
        records.append(cells)
    assert remaining==0 and next(it,None) is None
    return np.asarray(records).transpose(0,2,1,3).reshape(164,4,16,4)
