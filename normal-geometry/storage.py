"""Diagnostics for signed four-cell changes under discrete normal storage."""
import numpy as np


def delta(v):
    if v.ndim!=4 or v.shape[1]!=4 or v.shape[-1]!=3 or not np.isfinite(v).all():
        raise ValueError('Expected finite pair by cell by site directions')
    return (v[:,0]-v[:,1])-(v[:,2]-v[:,3])


def losses(d,q):
    if d.shape!=q.shape:
        raise ValueError('Mismatched contrasts')
    a,b = (np.linalg.norm(x,axis=-1)>1e-12 for x in (d,q))
    return int((a & ~b).sum()),int((~a & b).sum()),a.size


def ranking(gap):
    return 'increase' if gap>1e-10 else 'decrease' if gap< -1e-10 else 'tie'
