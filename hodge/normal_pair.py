"""Two complete normal maps in a fixed payload. No dependence on a replay."""
import numpy as np
import edge_code as spatial

MODES = ('Separate', 'Coupled', 'Chart', 'Linear', 'Arc')
CODECS = ('Direct', 'Cosine', 'Split')
K = np.array([0., 0., 1.])
UNIT_TOL = 1e-12


def length(x):
    return np.linalg.norm(x, axis=-1, keepdims=True)


def unit(x):
    r = length(x)
    if np.any(r == 0):
        raise ValueError('zero direction')
    return x/r


def exp(p, v):
    r = length(v)
    return np.cos(r)*p + np.sinc(r/np.pi)*v


def transport(p, q, v):
    denom = 1 + np.sum(p*q, axis=-1, keepdims=True)
    if np.any(denom <= 1e-12):
        raise ValueError('singular transport')
    return v - (p+q)*(np.sum(v*q, axis=-1, keepdims=True)/denom)


def chart(n):
    xy = n[..., :2]
    r = length(xy)
    angle = np.arctan2(r, n[..., 2:])
    return -xy*np.divide(angle, r, out=np.ones_like(r), where=r != 0)


def lift(x, z=0.):
    return np.concatenate((-x, np.full(x.shape[:-1]+(1,), z)), axis=-1)


def check(x, shape):
    if x.shape != shape or not np.isfinite(x).all():
        raise ValueError('shape or finite check')


def fields(normals, mode):
    normals = np.asarray(normals, dtype=float)
    check(normals, (2, 221, 3))
    if np.any(normals[..., 2] <= 0) or np.max(abs(length(normals)-1)) > UNIT_TOL:
        raise ValueError('need upward unit normals')
    if mode not in MODES:
        raise ValueError('unknown representation')
    if mode == 'Arc':
        a, b = normals
        m = unit(a+b)
        # The chord is tangent at m. This formula keeps equal branches exact.
        d = b-a
        r = length(d)
        half = np.arctan2(r, length(a+b))
        v = d*np.divide(half, r, out=np.zeros_like(r), where=r != 0)
        return np.stack((chart(m), -transport(m, K, v)[:, :2]))
    coords = (-normals[..., :2]/normals[..., 2:] if mode in ('Separate', 'Coupled')
              else chart(normals))
    if mode in ('Separate', 'Chart'):
        return coords
    a, b = coords
    return np.stack(((a+b)/2, (b-a)/2))


def restore(coords, mode):
    check(coords, (2, 221, 2))
    if mode not in MODES:
        raise ValueError('unknown representation')
    u, v = coords
    if mode == 'Arc':
        m = exp(K, lift(u))
        t = transport(K, m, lift(v))
        return np.stack((exp(m, -t), exp(m, t)))
    if mode in ('Coupled', 'Linear'):
        coords = np.stack((u-v, u+v))
    if mode in ('Separate', 'Coupled'):
        return unit(lift(coords, 1.))
    return exp(K, lift(coords))


def layout(codec, incoming):
    if codec not in CODECS or type(incoming) is not bool:
        raise ValueError('invalid layout')
    return (slice(1, None), 0) if incoming else (slice(None, -1), -1)


def write_field(x, codec, incoming):
    check(x, (221, 2))
    use, last = layout(codec, incoming)
    grid = x.reshape(17, 13, 2)
    edges = np.r_[grid[use, :, 0].ravel(), grid[:, use, 1].ravel()]
    return (spatial.encode(codec, edges) + spatial.pack(grid[last, :, 0], 4)
            + spatial.pack(grid[:, last, 1], 4))


def read_field(payload, codec, incoming):
    if len(payload) != 238:
        raise ValueError('field size')
    use, last = layout(codec, incoming)
    edges = spatial.decode(codec, payload[:214])
    grid = np.empty((17, 13, 2))
    grid[use, :, 0] = edges[:208].reshape(16, 13)
    grid[:, use, 1] = edges[208:].reshape(17, 12)
    grid[last, :, 0] = spatial.unpack(payload[214:225], 13, 4)
    grid[:, last, 1] = spatial.unpack(payload[225:], 17, 4)
    return grid.reshape(221, 2)


def encode(normals, mode, codec, incoming):
    return b''.join(write_field(x, codec, incoming) for x in fields(normals, mode))


def decode(payload, mode, codec, incoming):
    if len(payload) != 476:
        raise ValueError('pair size')
    values = np.stack([read_field(block, codec, incoming)
                       for block in (payload[:238], payload[238:])])
    result = restore(values, mode)
    check(result, (2, 221, 3))
    if np.max(abs(length(result)-1)) > UNIT_TOL:
        raise ValueError('not unit')
    return result


def response_terms(actual, prediction):
    """Mean squared errors from chord length and orientation."""
    x, y = (n[1]-n[0] for n in (actual, prediction))
    r, s = length(x), length(y)
    u = np.divide(x, r, out=np.zeros_like(x), where=r != 0)
    v = np.divide(y, s, out=np.zeros_like(y), where=s != 0)
    return np.mean((s-r)**2), np.mean(r*s*length(v-u)**2)


def metrics(actual, prediction):
    for n in (actual, prediction):
        check(n, (2, 221, 3))
    err = prediction-actual
    a, b = err

    def rms(x):
        return np.sqrt(np.mean(np.sum(x*x, axis=-1)))

    e, d, c = rms(err), rms(b-a), rms((a+b)/2)
    if not np.isclose(e*e, c*c+d*d/4, rtol=1e-12, atol=1e-28):
        raise ArithmeticError('error identity')
    return e, d, c, int(np.count_nonzero(prediction[..., 2] <= 0))
