"""Energy of four signed components on an equally weighted finite code grid."""
from math import fsum
import numpy as np


def classify(endpoint,drift):
    if abs(endpoint)<=1e-14 or abs(drift)<=1e-14:
        return 'tie'
    if endpoint<0<drift:
        return 'table endpoints, network drift'
    if drift<0<endpoint:
        return 'network endpoints, table drift'
    return 'table both' if endpoint<0 else 'network both'


def measure(error,one=False):
    z = np.asarray(error,dtype=float)
    if z.ndim!=3 or len(z)<2 or min(z.shape)<1 or not np.isfinite(z).all():
        raise ValueError('expected code by site by component')
    rows = []
    for k in ([1] if one else range(len(z))):
        x,u = z[:len(z)-k],z[k:]
        # Given k, the two starting codes are independent uniform draws.
        # For their midpoint and half-increment fields, split the energy
        # between the squared half-sum and squared half-difference.
        def split(a):
            center = a.mean(axis=0)
            half_var = np.sum((a-center)**2)/(2*len(a)*z.shape[1])
            return np.sum(center**2)/z.shape[1]+half_var,half_var
        weight = len(x)**2*(2 if k else 1)
        rows.append((weight,*split((x+u)/2),*split((u-x)/2)))
    n = sum(r[0] for r in rows)
    return n,tuple(fsum(r[0]*r[j] for r in rows)/n for j in range(1,5))
