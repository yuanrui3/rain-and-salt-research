"""Branch and paired RMS, with site and component axes kept separate."""
from math import fsum, sqrt
import numpy as np


def scores(values):
    # Pair, wet/dry order, early/late schedule, site, component.
    if (values.ndim != 5 or values.shape[1:3] != (2,2)
            or min(values.shape) <= 0 or not np.isfinite(values).all()):
        raise ValueError('invalid fields')
    delta = values[:,:,1] - values[:,:,0]
    contrast = delta[:,0] - delta[:,1]
    return tuple(float(np.sqrt(np.mean((v*v).sum(-1)))) for v in (delta,contrast))


def scalar(values):
    histories, pairs = [], []
    for wet,dry in values.tolist():
        for sites in zip(*wet,*dry,strict=True):
            for a,b,c,d in zip(*sites,strict=True):
                histories.extend(((b-a)**2,(d-c)**2))
                pairs.append(((b-d)-(a-c))**2)
    n = len(values)*values.shape[3]
    return sqrt(fsum(histories)/(2*n)),sqrt(fsum(pairs)/n)


def verified(values):
    observed = scores(values)
    np.testing.assert_allclose(observed,scalar(values),rtol=0,atol=1e-12)
    return observed
