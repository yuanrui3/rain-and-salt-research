"""Independent checks on invented inputs only, before any stamp scores."""
from math import cos, sin, pi, sqrt
import struct
import numpy as np
import edge_code as code


def same(a, b):
    np.testing.assert_allclose(a, b, atol=1e-12, rtol=0)


def rejected(func, *args):
    try:
        func(*args)
    except ValueError:
        return
    raise AssertionError('invalid input accepted')


def read(raw, label):
    # Read each byte as eight individual bits in increasing significance.
    bits = 7 if label == 'Height' else 4
    sizes = {'Split': [220, 192], 'Height': [220]}.get(label, [208, 204])
    out = []
    for size in sizes:
        peak, = struct.unpack('<f', raw[:4])
        length = (size*bits+7)//8
        flags = [int(bit) for v in raw[4:4+length] for bit in format(v, '08b')[::-1]]
        assert not any(flags[size*bits:])
        high = 63 if bits == 7 else 7
        for k in range(size):
            n = sum(x*2**j for j, x in enumerate(flags[k*bits:k*bits+bits]))
            assert 0 <= n <= high*2
            out.append((n-high)/high*peak)
        raw = raw[4+length:]
    assert not raw
    return np.array(out)


def grid_check():
    d, b = code.operators()
    assert d.shape == (412, 221) and b.shape == (412, 192)
    rng = np.random.default_rng(4317)
    h = rng.normal(size=(17, 13))
    f = rng.normal(size=(16, 12))
    same(d @ h.ravel(), np.r_[np.diff(h, axis=0).ravel(), np.diff(h, axis=1).ravel()])
    same(b @ f.ravel(), np.r_[np.diff(np.pad(f, ((0,0),(1,1))), axis=1).ravel(),
                               -np.diff(np.pad(f, ((1,1),(0,0))), axis=0).ravel()])
    assert not (d.T @ b).any()
    for label in code.LAYOUT:
        a = code.basis(label)
        same(a.T @ a, np.eye(a.shape[1]))
    for n in (12, 13, 16, 17):
        for k in range(n):
            same(code.modes(n)[:, k], [sqrt((2 if k else 1)/n)*cos((2*j+1)*k*pi/(2*n))
                                        for j in range(n)])
            same(code.modes(n, True)[:, k], [sqrt(2/(n+1))*sin((j+1)*(k+1)*pi/(n+1))
                                             for j in range(n)])
    q = code.basis('Split')
    same(q[:, :220].T @ b, 0.)
    same(q[:, 220:].T @ d, 0.)
    x, y = d @ h.ravel(), b @ f.ravel()
    same(code.project(x+y), [x, y])
    # One square with a unit rise all the way round. Best height is constant.
    loop = b[:, 0]
    assert set(np.flatnonzero(loop)) == {0, 1, 208, 220}
    same(code.project(loop)[0], 0.)
    same(np.linalg.norm(loop)/2, 1.)
    same(code.project(x)[1], 0.)
    same(code.project(y)[0], 0.)
    same(code.project(np.ones(412))[1], 0.)
    # All impulses independently via the least-squares system with corner fixed.
    w = d[:, 1:]
    direct = w @ np.linalg.solve(w.T @ w, w.T)
    same(code.project(np.eye(412))[0], direct)
    return [x, y, x+y, np.zeros(412), np.ones(412), *np.eye(412)[[0, 207, 208, 411]]]


def run():
    cases = grid_check()
    n_bad = 0
    for label in ('Direct', 'Cosine', 'Split', 'Height'):
        q = code.basis(label)
        for edges in cases:
            data = code.encode(label, edges)
            assert len(data) == (197 if label == 'Height' else 214)
            decoded = code.decode(label, data)
            same(q @ read(data, label), decoded)
            same(code.decode(label, code.encode(label, -edges)), -decoded)
            grad, cycle = code.project(edges)
            same(edges @ edges, grad @ grad + cycle @ cycle)
            g, c = code.project(edges-decoded)
            same(np.sum((edges-decoded)**2), g @ g + c @ c)
            if label == 'Height':
                same(c, cycle)
            if not edges.any():
                assert not decoded.any()
        z = code.encode(label, np.zeros(412))
        bad = [z[:-1], z+b'0', z[:4]+b'\xff'+z[5:], z[:4]+b'\0'+z[5:]]
        if label == 'Height':
            bad.append(z[:-1]+b'\x80')
        for value in (-1., np.nan, np.inf, -np.inf):
            bad.append(struct.pack('<f', value)+z[4:])
        for payload in bad:
            rejected(code.decode, label, payload)
        n_bad += len(bad)
        for value in (np.nan, np.inf, 1e100, 1e-70):
            rejected(code.encode, label, np.full(412, value))
            n_bad += 1
    # Both half-integer tie directions and negative counterparts.
    for width in (4, 7):
        m = 2**(width-1)-1
        vals = np.array([m, .5, 1.5, 2.5, -.5, -1.5, -2.5])
        same(code.unpack(code.pack(vals, width), len(vals), width), [m, 0, 2, 2, 0, -2, -2])
    print('PASS all 412 projections,', 4*len(cases), 'streams and', n_bad, 'invalid inputs')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
