"""Independent decoder for the outgoing Split comparison. No encoding imports."""
from functools import lru_cache
from math import cos, sin, hypot, isfinite, pi
from struct import unpack
import numpy as np


def block(stream, count):
    scale, = unpack('<f', stream.read(4))
    if not isfinite(scale) or scale < 0:
        raise ValueError('bad peak')
    digits = []
    for b in stream.read((count+1)//2):
        digits.extend(divmod(b, 16)[::-1])
    if len(digits) < count or any(digits[count:]):
        raise ValueError('truncation or padding')
    values = np.array(digits[:count])-7
    if max(values) > 7 or (not scale and values.any()):
        raise ValueError('coefficient')
    return values*(scale/7)


@lru_cache(None)
def columns():
    # Compute the differences of spatial waves directly, without matrices
    # for incidence or a call to the writer's transform.
    def wave(n, i, dual):
        if dual:
            return [sin(pi*(x+1)*(i+1)/(n+1)) for x in range(n)]
        return [cos(pi*(x+.5)*i/n) for x in range(n)]

    q = []
    for dual in (False, True):
        nx, ny = (16, 12) if dual else (17, 13)
        for i in range(nx):
            for j in range(ny):
                if not dual and i == j == 0:
                    continue
                h = np.outer(wave(nx, i, dual), wave(ny, j, dual))
                if dual:
                    x = np.diff(np.pad(h, ((0, 0), (1, 1))), axis=1)
                    y = -np.diff(np.pad(h, ((1, 1), (0, 0))), axis=0)
                else:
                    x, y = np.diff(h, axis=0), np.diff(h, axis=1)
                v = np.r_[x.ravel(), y.ravel()]
                q.append(v/hypot(*v))
    return np.stack(q, axis=1)


def field(stream):
    basis = columns()
    v = basis @ np.r_[block(stream, 220), block(stream, 192)]
    east = np.r_[v[:208], block(stream, 13)]
    north = np.column_stack((v[208:].reshape(17, 12), block(stream, 17))).ravel()
    return np.column_stack((east, north))


def meridian(u):
    # Rotate the pole down the longitude indicated by -u, in the
    # radial-vertical plane. The perpendicular horizontal axis is fixed.
    theta = hypot(*u)
    if not theta:
        return np.eye(3)
    d = np.array([-u[0]/theta, -u[1]/theta, 0.])
    e = np.array([-d[1], d[0], 0.])
    k = np.array([0., 0., 1.])
    return (np.outer(cos(theta)*d-sin(theta)*k, d) + np.outer(e, e)
            + np.outer(sin(theta)*d+cos(theta)*k, k))


def pair(stream, mode):
    u, v = field(stream), field(stream)
    if stream.read(1):
        raise ValueError('trailing data')
    if mode == 'Arc':
        return np.stack([(meridian(x) @ np.stack((meridian(-y)[:, 2],
                                                  meridian(y)[:, 2]), axis=1))
                         for x, y in zip(u, v, strict=True)]).transpose(2, 0, 1)
    if mode in ('Coupled', 'Linear'):
        u, v = u-v, u+v
    if mode in ('Separate', 'Coupled'):
        return np.array([[[-x/hypot(x, y, 1), -y/hypot(x, y, 1), 1/hypot(x, y, 1)]
                          for x, y in branch] for branch in (u, v)])
    if mode in ('Chart', 'Linear'):
        return np.array([[meridian(x)[:, 2] for x in branch] for branch in (u, v)])
    raise ValueError('unknown mode')
