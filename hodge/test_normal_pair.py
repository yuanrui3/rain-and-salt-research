"""Geometry, packing and error checks on invented data only."""
from math import fsum, sqrt, acos
import numpy as np
import normal_pair as p


def same(x, y, tol=3e-14):
    np.testing.assert_allclose(x, y, rtol=0, atol=tol)


def reject(fun, *args):
    try:
        fun(*args)
    except ValueError:
        return
    raise AssertionError('accepted invalid value')


def rotate(a, b, v):
    # Rodrigues rotation, independent of the rational transport formula.
    s = np.cross(a, b)
    axis = s/np.linalg.norm(s)
    return (v*(a@b)+np.cross(s, v)+(1-a@b)*(axis@v)*axis)


def geometry():
    a = np.array([2., -3., 4.])/sqrt(29)
    b = np.array([-1., 4., 2.])/sqrt(21)
    normals = np.repeat(np.stack([a, b])[:, None], 221, axis=1)
    xy, uv = p.fields(normals, 'Arc')[:, 0]
    h = acos(a@b)/2
    m = (a+b)/(2*np.cos(h))
    v = h*(b-m*np.cos(h))/np.sin(h)
    same(np.linalg.norm(uv), h)
    same(-np.r_[uv, 0], rotate(m, p.K, v))
    same(p.transport(m, p.K, v), rotate(m, p.K, v))
    same(p.exp(p.K, np.r_[-xy, 0]), m)
    # A rotation around the pole commutes with this choice of moving frame.
    rot = np.array([[.8, .6, 0.], [-.6, .8, 0.], [0., 0., 1.]])
    same(p.fields(normals@rot, 'Arc'), p.fields(normals, 'Arc')@rot[:2, :2])
    reject(p.transport, p.K, -p.K, np.array([1., 0., 0.]))
    reject(p.unit, np.zeros(3))
    reject(p.fields, -normals, 'Arc')
    reject(p.fields, normals*.9, 'Chart')
    reject(p.fields, normals*float('nan'), 'Chart')
    reject(p.fields, normals, 'unsupported')
    # Valid directions can face down after quantization. Count, never fold.
    xy = np.zeros((2, 221, 2))
    xy[1, :, 0] = np.pi
    down = p.restore(xy, 'Arc')
    assert p.metrics(normals, down)[-1] == 442
    xy[0, :, 0] = np.pi
    reject(p.restore, xy, 'Arc')


def border():
    for incoming in (False, True):
        # Include the shared corner twice, once per component.
        for axis, xcount, ycount in [(0, 1, 13), (1, 17, 1)]:
            for i in range(xcount):
                for j in range(ycount):
                    x = np.zeros((221, 2))
                    ix = i if axis else (0 if incoming else 16)
                    iy = (0 if incoming else 12) if axis else j
                    x[ix*13+iy, axis] = -.125
                    data = p.write_field(x, 'Split', incoming)
                    assert len(data) == 238
                    same(p.read_field(data, 'Split', incoming), x, 0)
                    other = p.write_field(x, 'Direct', not incoming)
                    same(p.read_field(other, 'Direct', not incoming), x, 0)


def check_metrics(actual, pred):
    a, b = (pred-actual).reshape(2, -1)
    scores = [sqrt(fsum(x*x+y*y for x, y in zip(a, b))/442),
              sqrt(fsum((y-x)**2 for x, y in zip(a, b))/221),
              sqrt(fsum((y+x)**2 for x, y in zip(a, b))/884)]
    e, d, c, down = p.metrics(actual, pred)
    same([e, d, c], scores)
    size, direction = p.response_terms(actual, pred)
    same(size+direction, d*d)
    x, y = actual[1]-actual[0], pred[1]-pred[0]
    products = [sqrt((u@u)*(v@v)) - u@v for u, v in zip(x, y)]
    same(direction, 2*fsum(products)/221)
    assert down == sum(x[2] <= 0 for branch in pred for x in branch)


def cases():
    rng = np.random.default_rng(196)
    raw = rng.normal(size=(2, 221, 3))
    raw[..., 2] = abs(raw[..., 2])+.02
    pair = raw/np.linalg.norm(raw, axis=-1, keepdims=True)
    equal = np.stack((pair[0], pair[0]))
    pole = np.broadcast_to(p.K, pair.shape)
    for data in (pair, equal, pole, np.broadcast_to(pair[:, 0:1], pair.shape)):
        for mode in p.MODES:
            same(p.restore(p.fields(data, mode), mode), data)
            for codec in p.CODECS:
                for incoming in (False, True):
                    args = mode, codec, incoming
                    payload = p.encode(data, *args)
                    assert len(payload) == 476
                    y = p.decode(payload, *args)
                    if data is equal:
                        same(y[0], y[1], 0)
                    same(y[::-1], p.decode(p.encode(data[::-1], *args), *args))
                    check_metrics(data, y)
                    if data is pole:
                        same(y, data, 0)
    reject(p.decode, payload[1:], *args)
    reject(p.decode, payload+b'X', *args)
    for index in (224, 237, 462, 475, 4, 242):
        bad = bytearray(payload)
        bad[index] = 255
        reject(p.decode, bytes(bad), *args)
    check_metrics(pair, -pair)
    # Equal magnitude, reversed direction. A missing response has only size loss.
    d2 = np.mean(np.sum((pair[1]-pair[0])**2, axis=-1))
    same(p.response_terms(pair, pair[::-1]), [0., 4*d2])
    same(p.response_terms(pair, equal), [d2, 0.])
    same(p.response_terms(equal, pair), [d2, 0.])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    geometry()
    border()
    cases()
    print('PASS transport, angle, rotation, 60 border impulses, 120 pairs and invalid streams')
