"""Reference encoder via divergence, square sums and known grid eigenvalues."""
from math import sin, cos, pi, sqrt
import struct
import numpy as np


def transform(signal, sine=False):
    def axis(n):
        if sine:
            return np.array([[sqrt(2/(n+1))*sin(pi*k*j/(n+1))
                              for j in range(1, n+1)] for k in range(1, n+1)])
        return np.array([[sqrt((2 if k else 1)/n)*cos(pi*k*(2*j+1)/(2*n))
                          for j in range(n)] for k in range(n)])
    n, m = signal.shape
    return axis(n) @ signal @ axis(m).T


def blocks(vector):
    east = vector[:208].reshape(16, 13)
    north = vector[208:].reshape(17, 12)
    net = np.zeros((17, 13))
    net[1:] += east
    net[:-1] -= east
    net[:, 1:] += north
    net[:, :-1] -= north
    around = east[:, :-1] + north[1:] - east[:, 1:] - north[:-1]
    root = np.array([[2*sqrt(sin(pi*i/34)**2+sin(pi*j/26)**2)
                      for j in range(13)] for i in range(17)])
    gradient = transform(net).ravel()[1:]/root.ravel()[1:]
    cycle = transform(around, True)/root[1:, 1:]
    return {'Direct': (east, north), 'Cosine': (transform(east), transform(north)),
            'Height': (gradient,), 'Split': (gradient, cycle)}


def write(raw, width):
    values = list(map(float, raw.flat))
    header = struct.pack('<f', max(map(abs, values)))
    peak, = struct.unpack('<f', header)
    limit = (2**width-2)//2
    bits = []
    for v in values:
        signed = round(v*limit/peak) if peak else 0
        value = min(limit, max(-limit, signed))+limit
        bits.extend((value // (2**k)) % 2 for k in range(width))
    return header + bytes(sum(v*2**k for k, v in enumerate(bits[i:i+8]))
                          for i in range(0, len(bits), 8))


def verify(e, encode):
    for label, arrays in blocks(e).items():
        width = 7 if label == 'Height' else 4
        data = b''.join(write(x, width) for x in arrays)
        assert data == encode(label, e), label


def controls():
    import edge_code as ec
    rng = np.random.default_rng(5167)
    cases = [np.zeros(412), *np.eye(412)[[0, 207, 208, 411]], *rng.normal(size=(10, 412))]
    for e in cases:
        verify(e, ec.encode)
    for name in ec.LAYOUT:
        def edited(label, e):
            data = ec.encode(label, e)
            if label == name:
                return data[:7] + bytes([data[7] ^ 4]) + data[8:]
            return data
        try:
            verify(cases[-1], edited)
        except AssertionError as exc:
            assert exc.args == (name,)
        else:
            raise AssertionError('altered stream accepted')
    print('PASS 60 independent encodings and four one-bit changes')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
