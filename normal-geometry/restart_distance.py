"""Distances between two time by site by component arrays."""
from math import fsum,sqrt
import numpy as np


def distance(a,b):
    if a.shape!=b.shape or a.ndim!=3 or not all(a.shape):
        raise ValueError('Expected matching nonempty fields')
    diff = np.asarray(a,float)-np.asarray(b,float)
    if not np.isfinite(diff).all():
        raise ValueError('Nonfinite component')
    inst = np.sqrt(np.mean(np.sum(diff*diff,axis=2),axis=1))
    joint = float(np.sqrt(np.mean(inst*inst)))
    scalar = [sqrt(fsum(x*x for x in row.flat)/len(row)) for row in diff]
    np.testing.assert_allclose(inst,scalar,rtol=0,atol=1e-12)
    assert abs(joint-sqrt(fsum(x*x for x in diff.flat)/(len(a)*a.shape[1])))<=1e-12
    return inst,joint


def events(inst):
    if np.any(abs(inst-1e-10)<=1e-12):
        raise ValueError('Ambiguous separation')
    return inst>1e-10


def timing(mask):
    indices = np.flatnonzero(mask)
    return (10*int(indices[0]) if len(indices) else None,len(indices))
