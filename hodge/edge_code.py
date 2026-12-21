"""Small rectangular-grid slope codes. No training or surface data."""
import struct
from functools import lru_cache
import numpy as np

NX, NY = 17, 13
EAST, NORTH = (NX-1)*NY, NX*(NY-1)
E = EAST + NORTH
V = NX*NY
G = V-1
ROT = (NX-1)*(NY-1)
LAYOUT = {'Direct': (4, (EAST, NORTH)), 'Cosine': (4, (EAST, NORTH)),
          'Split': (4, (G, ROT)), 'Height': (7, (G,))}


def modes(n, sine=False):
    x = np.arange(n)
    if sine:
        return np.sqrt(2/(n+1))*np.sin(np.pi*np.outer(x+1, x+1)/(n+1))
    a = np.sqrt(2/n)*np.cos(np.pi*np.outer(x+.5, x)/n)
    a[:, 0] = 1/np.sqrt(n)
    return a


@lru_cache(None)
def operators():
    d = np.zeros((E, V))
    b = np.zeros((E, ROT))
    for i in range(NX):
        for j in range(NY):
            k = i*NY+j
            east, north = k, EAST+i*(NY-1)+j
            if i < NX-1:
                d[east, [k, k+NY]] = (-1, 1)
            if j < NY-1:
                d[north, [k, k+1]] = (-1, 1)
            if i < NX-1 and j < NY-1:
                b[[east, north+NY-1, east+1, north], north-EAST] = (1, 1, -1, -1)
    return d, b


@lru_cache(None)
def basis(name):
    if name == 'Direct':
        return np.eye(E)
    if name == 'Cosine':
        q = np.zeros((E, E))
        q[:EAST, :EAST] = np.kron(modes(NX-1), modes(NY))
        q[EAST:, EAST:] = np.kron(modes(NX), modes(NY-1))
        return q
    d, b = operators()
    if name == 'Height':
        g = d @ np.kron(modes(NX), modes(NY))[:, 1:]
        return g/np.linalg.norm(g, axis=0)
    if name == 'Split':
        c = b @ np.kron(modes(NX-1, True), modes(NY-1, True))
        return np.column_stack((basis('Height'), c/np.linalg.norm(c, axis=0)))
    raise ValueError(name)


def pack(values, bits):
    if not np.isfinite(values).all():
        raise ValueError('nonfinite coefficient')
    high = np.max(np.abs(values))
    with np.errstate(over='ignore', under='ignore'):
        scale = float(np.float32(high))
    if not np.isfinite(scale) or (high and not scale):
        raise ValueError('unrepresentable peak')
    m = (1 << (bits-1))-1
    signed = np.clip(np.rint(m*values/scale), -m, m) if scale else values
    payload = sum((int(v)+m) << (i*bits) for i, v in enumerate(signed))
    return struct.pack('<f', scale) + payload.to_bytes((len(values)*bits+7)//8, 'little')


def unpack(data, n, bits):
    if len(data) != 4+(n*bits+7)//8:
        raise ValueError('block size')
    peak, = struct.unpack_from('<f', data)
    if not np.isfinite(peak) or peak < 0:
        raise ValueError('invalid peak')
    payload = int.from_bytes(data[4:], 'little')
    if payload >> (n*bits):
        raise ValueError('nonzero padding')
    m = (1 << (bits-1))-1
    codes = np.array([(payload >> (i*bits)) & (2*m+1) for i in range(n)])
    if (codes > 2*m).any() or (not peak and (codes != m).any()):
        raise ValueError('invalid coefficient')
    return (codes-m)*peak/m


def encode(name, edges):
    bits, sizes = LAYOUT[name]
    if edges.shape != (E,) or not np.isfinite(edges).all():
        raise ValueError('invalid edges')
    y = basis(name).T @ edges
    return b''.join(pack(a, bits) for a in np.split(y, np.cumsum(sizes)[:-1]))


def decode(name, data):
    bits, sizes = LAYOUT[name]
    start, coeff = 0, []
    for size in sizes:
        stop = start+4+(size*bits+7)//8
        coeff.append(unpack(data[start:stop], size, bits))
        start = stop
    if start != len(data):
        raise ValueError('extra data')
    return basis(name) @ np.concatenate(coeff)


def project(edges):
    q = basis('Height')
    grad = q @ (q.T @ edges)
    return grad, edges-grad
