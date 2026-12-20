"""Standardized moments of independent uniform choices, through order six."""
from math import comb, fsum, sqrt
import numpy as np

EPS = 1e-10


def add(a, b):
    return np.array([fsum(comb(k,i)*a[i]*b[k-i] for i in range(k+1))
                     for k in range(7)])


def expectations(mom, h):
    poly = np.array([h,-2*h-1,h+2,-1])
    return float(poly @ mom[:4]), float(np.convolve(poly,poly) @ mom)


def strict_bound(blocks):
    x = np.asarray(blocks, dtype=float)
    assert x.ndim == 2 and np.isfinite(x).all() and x.size
    mu = float(x.mean())
    if abs(mu) <= EPS:
        return None
    centered = np.sign(mu)*(x-x.mean(axis=1,keepdims=True))/len(x)
    sd = sqrt((centered**2).mean(axis=1).sum())
    if np.all(x == x[:,:1]):
        return mu, 0., None, None, 0.
    assert sd > 0
    z = centered / sd
    row_mom = np.stack([(z**i).mean(axis=1) for i in range(7)],axis=1)
    total = np.array([1.]+[0.]*6)
    for row in row_mom:
        total = add(total,row)
    np.testing.assert_allclose(total[:3],[1.,0.,1.],atol=1e-10,rtol=0)
    first,second = expectations(total, (-EPS-abs(mu))/sd)
    assert second >= 0
    lower = max(first,0.)**2 / second if second else 0.
    assert 0 <= lower <= 1+1e-10
    return mu,sd,total,(first,second),lower
