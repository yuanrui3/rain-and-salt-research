"""Signed interaction, pooled branch error and orthogonal decomposition."""
from itertools import product
from collections import Counter
from math import isfinite
import numpy as np

INDICES = tuple(i for i in range(2,15) if i!=8)
SIGNS = ('lower','tie','higher')
BASIS = np.array([[1,1,1,1],[1,-1,1,-1],[-1,-1,1,1],[-1,1,1,-1]])/4


def scores(error):
    e = np.asarray(error,dtype=float)
    if e.shape!=(4,64) or not np.isfinite(e).all():
        raise ValueError('need four complete rows of 64 channels')
    parts = np.mean((BASIS@e)**2,axis=1)
    pooled = np.mean(e**2)
    if not isfinite(pooled) or abs(sum(parts)-pooled)>1e-14:
        raise ArithmeticError('energy check failed')
    return (4*np.sqrt(parts[-1]),np.sqrt(pooled),*parts)


def direction(change):
    if not isfinite(change):
        raise ValueError('nonfinite change')
    return 'higher' if change>1e-10 else 'lower' if change< -1e-10 else 'tie'


def counts(rows):
    """Per index supply ((close, matching) for interaction, same for pooled)."""
    if set(rows)!=set(INDICES):
        raise ValueError('incomplete duration grid')
    labels = tuple(product(SIGNS,repeat=2))
    joint = Counter()
    tables = [Counter(),Counter()]
    for key in INDICES:
        pair = rows[key]
        if len(pair)!=2 or any(p not in labels for p in pair):
            raise ValueError('two joint outcomes required')
        for table,p in zip(tables,pair,strict=True):
            table[p]+=1
        joint[tuple(p==('lower','higher') for p in pair)]+=1
    return (tuple(tuple(t[p] for p in labels) for t in tables),
            tuple(joint[p] for p in product((True,False),repeat=2)))
