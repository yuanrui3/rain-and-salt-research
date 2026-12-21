"""Collect a shared-axis gap and enclose unsampled upward axes."""
from collections import defaultdict
from math import fsum, hypot, pi
import numpy as np
from horizon import terms, unit

GUARD = 1e-13
THRESHOLD = 1e-12


def collect(pairs):
    if not len(pairs):
        raise ValueError('at least one centre required')
    coeff = defaultdict(list)
    constants = []
    for x, y in pairs:
        for sign, (normals, weights) in ((1, x), (-1, y)):
            linear, angular, _ = terms(normals, weights, (0.,0.,1.))
            constants.extend([sign*linear, sign*angular])
            ns = tuple(map(unit, normals))
            d = [fsum(n[j]*w for n, w in zip(ns, weights, strict=True)) for j in range(3)]
            for n, w in zip(ns, weights, strict=True):
                coeff[n].append(tuple(sign*w*t for t in d))
    scale = 3*pi*len(pairs)
    sites = sorted(coeff)
    b = [[fsum(v[j] for v in coeff[n])/scale for j in range(3)] for n in sites]
    return fsum(constants)/len(pairs), np.array(sites), np.array(b)


def angles(theta, phi):
    t, p = np.broadcast_arrays(theta, phi)
    return np.stack([np.sin(t)*np.cos(p), np.sin(t)*np.sin(p), np.cos(t)], axis=-1)


class Gap:
    def __init__(self, constant, normals, coefficients):
        self.offset = float(constant)
        self.n = np.asarray(normals, dtype=float)
        self.b = np.asarray(coefficients, dtype=float)
        if self.n.shape != self.b.shape or self.n.ndim != 2 or self.n.shape[1] != 3:
            raise ValueError('one three-vector per atom')
        if not np.isfinite(self.b).all() or not np.isfinite(self.offset):
            raise ValueError('nonfinite field')
        np.testing.assert_allclose(np.linalg.norm(self.n, axis=1), 1, rtol=0, atol=1e-14)
        self.bn = np.einsum('ij,ij->i', self.n, self.b)
        self.size = fsum(hypot(*v) for v in self.b)

    def __call__(self, axes):
        h = np.asarray(axes, dtype=float).reshape(-1,3)
        np.testing.assert_allclose(np.linalg.norm(h, axis=1), 1, rtol=0, atol=1e-14)
        out = []
        for j in range(0, len(h), 256):
            a = h[j:j+256]
            c = np.clip(a @ self.n.T, -1, 1)
            s = np.sqrt((1-c)*(1+c))
            beta = np.arctan2(s, c)
            v = s*(a @ self.b.T) - beta*self.bn
            out.append(self.offset+v.sum(axis=1))
        return np.concatenate(out)


def enclosure(size, n):
    return 5*size*(pi/(2*n))**2/8


def search(gap):
    """Yield level, unique samples, observed max, axis, upper limit and verdict."""
    n = 16
    cells = {(i,j) for i in range(n) for j in range(4*n)}
    cache = {}
    discarded = -np.inf
    while True:
        keys = sorted({(i+di, (j+dj)%(4*n) if i+di else 0) for i,j in cells
                       for di in (0,1) for dj in (0,1)} - cache.keys())
        step = pi/(2*n)
        if keys:
            t, p = np.array(keys).T*step
            cache.update(zip(keys, gap(angles(t,p)), strict=True))
        key = max(cache, key=cache.get)
        axis = angles(key[0]*step, key[1]*step)
        best = cache[key]
        radius = enclosure(gap.size, n) + GUARD
        active = []
        upper = discarded
        for i,j in sorted(cells):
            peak = max(cache[i+di,(j+dj)%(4*n) if i+di else 0]
                       for di in (0,1) for dj in (0,1))
            bound = peak + radius
            upper = max(upper, bound)
            if bound < -THRESHOLD:
                discarded = max(discarded, bound)
            else:
                active.append((i,j))
        decision = ('witness' if best-GUARD > THRESHOLD else
                    'win' if upper < -THRESHOLD else 'unresolved')
        yield n, len(cache), best, axis, upper, decision
        if decision != 'unresolved' or n == 512 or gap.size == 0:
            break
        n *= 2
        cells = {(2*i+di,2*j+dj) for i,j in active for di in (0,1) for dj in (0,1)}
        cache = {(2*i,2*j): value for (i,j), value in cache.items()}
