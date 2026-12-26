"""Per-pair schedule drift and transitions between coverage sources."""
from math import fsum, sqrt
import numpy as np


def drift(field):
    x = np.asarray(field, dtype=float)
    if (x.ndim != 4 or x.shape[1] != 4 or x.shape[-1] not in (1, 3)
            or not x.size or not np.isfinite(x).all()):
        raise ValueError('Expected finite pairs by four cells by sites by components')
    delta = (x[:,2]-x[:,3]) - (x[:,0]-x[:,1])
    vector = np.sqrt(np.mean(np.sum(delta**2, axis=-1), axis=-1))
    scalar = []
    for wet0, dry0, wet1, dry1 in x.tolist():
        squares = ((c-a - (d-b))**2
                   for site in zip(wet0, dry0, wet1, dry1)
                   for a,b,c,d in zip(*site))
        scalar.append(sqrt(fsum(squares)/len(wet0)))
    np.testing.assert_allclose(vector, scalar, rtol=0, atol=1e-12, equal_nan=False)
    return vector, np.asarray(scalar)


def transitions(reference, predicted):
    """Inputs are higher minus lower RMS. Indices 0, 1, 2 mean better, tie, worse."""
    x = np.asarray([reference, predicted], dtype=float)
    if x.ndim != 2 or not x.size or not np.isfinite(x).all():
        raise ValueError('Expected two finite vectors of the same length')
    i,j = np.where(abs(x) <= 1e-9, 1, 1 + np.sign(x)).astype(int)
    counts = np.zeros((3,3), dtype=int)
    np.add.at(counts, (i,j), 1)
    flips = set(np.flatnonzero(abs(i-j) == 2))
    return counts, flips
